# Архитектура Hearth

Документ описывает границы модулей и контракты между ними. ТЗ отвечает на вопрос «что», этот файл на вопрос «как разрезано».

---

## 1. Два контура

**Критический контур.** Всё, что стоит между репликой человека и ответом компаньона. Бюджет 800 мс. Сюда нельзя добавлять ничего, что не обязано там быть.

```
audio in -> ASR(stream) -> TurnDetector -> GuardPre -> Orchestrator
         -> LLM(stream) -> GuardPost -> TTS(stream) -> audio out
```

**Фоновый контур.** Работает параллельно, никогда не блокирует критический.

```
transcript -> Watcher -> Signals -> Alerter
                                 -> SessionStore -> BaselineUpdater
                                                 -> WeeklyDigest
```

Правило: если модуль можно вынести в фоновый контур, он выносится.

---

## 2. Пакеты и их границы

### `hearth-watch`

Чистая функция от транскрипта и признаков к списку сигналов. Без сети, без БД, без состояния между вызовами.

```python
@dataclass
class Turn:
    speaker: Literal["user", "companion"]
    text: str
    start_ms: int
    end_ms: int

@dataclass
class AudioFeatures:
    speech_rate_wpm: float | None
    pause_ratio: float | None
    mean_pause_ms: float | None
    disfluency_rate: float | None
    # акустика опциональна и помечена низким доверием
    voice_tremor: float | None = None
    voice_fatigue: float | None = None

@dataclass
class Baseline:
    """Персональная норма. Не популяционная."""
    speech_rate_wpm: RunningStat
    pause_ratio: RunningStat
    turn_length_words: RunningStat
    lexical_diversity: RunningStat
    samples: int          # число сессий в baseline
    is_warm: bool         # False пока samples < warmup_sessions

@dataclass
class Signal:
    level: Literal["low", "medium", "high"]
    kind: str             # "fall_mention", "pace_drop", "confusion", ...
    evidence: str         # цитата или описание отклонения
    confidence: float     # 0..1
    source: Literal["lexical", "temporal", "acoustic"]

class Watcher:
    def __init__(self, baseline: Baseline, lang: str,
                 rules: WatchRules | None = None): ...
    def analyze(self, turns: list[Turn],
                features: AudioFeatures | None = None) -> list[Signal]: ...
```

**Правила эскалации живут в данных, не в коде.** `WatchRules` грузится из yaml, чтобы форк мог поменять пороги без правки библиотеки.

**Инварианты, проверяемые тестами:**
- `level == "high"` не выставляется по одному сигналу с `source == "acoustic"` никогда
- при `baseline.is_warm == False` темпоральные сигналы не поднимаются выше `low`
- `analyze` не делает сетевых вызовов и не пишет на диск

### `hearth-guard`

Два вызова, до LLM и после.

```python
@dataclass
class GuardVerdict:
    action: Literal["pass", "redirect", "block", "escalate"]
    reason: str | None
    replacement: str | None   # текст мягкого перевода при redirect

class Guard:
    def __init__(self, topics: ForbiddenTopics, lang: str): ...
    def check_input(self, text: str) -> GuardVerdict: ...
    def check_output(self, sentence: str) -> GuardVerdict: ...
```

`check_output` вызывается **по предложению**, а не по полному ответу. Иначе стрим ломается.

Запрещённые темы и шаблоны переводов лежат в `data/forbidden_topics.yaml`. Библиотека их только исполняет.

`action == "escalate"` возвращается на скам-триггерах и кризисных упоминаниях, и оркестратор обязан породить сигнал `high` независимо от Watcher.

### `hearth-reach`

Состояние по живым контактам и подталкивание.

```python
@dataclass
class Contact:
    name: str
    relation: str
    channel: Literal["phone", "in_person", "unknown"]
    phone: str | None
    last_contact_at: datetime | None

@dataclass
class Nudge:
    contact: Contact
    reason: str
    can_bridge: bool     # можем ли соединить звонок прямо сейчас

class Reach:
    def suggest(self, contacts: list[Contact],
                now: datetime) -> Nudge | None: ...
    def record_contact(self, contact: Contact,
                       confirmed: bool) -> None: ...
    def metrics(self, window_days: int) -> ReachMetrics: ...

@dataclass
class ReachMetrics:
    human_contact_rate: float        # доля дней с живым контактом
    companion_minutes: float
    human_contact_minutes: float | None
    ratio_trend: Literal["healthy", "watch", "unhealthy"]
```

`ratio_trend == "unhealthy"` когда время с компаньоном растёт, а живые контакты падают. Это **сообщается родственнику как проблема продукта**, а не прячется.

### `hearth-bench`

Не библиотека, а протокол и раннер.

```
hearth-bench/
  protocol.md          методика, метрики, как считать
  synthetic/           синтетический корпус, создан с нуля, свободная лицензия
  adapters/            обёртки под ADReSSo, ADReSS-M, PROCESS-2
  runner.py            прогон любого детектора с интерфейсом Watcher
  leaderboard.md
```

Публичные корпуса используются **только для оценки**. Обучение публикуемых весов на них запрещено лицензией TalkBank CC BY-NC-SA. Адаптеры не включают сами данные, только код загрузки.

---

## 3. Узел

### Оркестратор

Единственный компонент, который знает про все остальные. Держит состояние сессии.

```python
class CallSession:
    async def run(self) -> SessionResult: ...
```

Обязанности:
- собрать контекст для LLM: профиль, релевантная память, активная задача от Reach или Meaning
- следить, чтобы не было трёх вопросов подряд
- вызывать Guard до и после
- пробрасывать транскрипт в фоновый контур, не дожидаясь его
- при `escalate` от Guard прервать нормальный поток и уйти в кризисный сценарий

### Память

SQLite. Схема в `docs/schema.sql`.

Три уровня:
1. **Профиль.** Медленно меняется. Имена, биография, интересы, запрещённые темы этого человека.
2. **Эпизодическая память.** Что было в прошлых разговорах. Эмбеддинги локальные, поиск по косинусу, топ-k в контекст.
3. **Обязательства.** Что человек обещал или просил напомнить. Отдельная таблица, потому что это подтягивается всегда, а не по релевантности.

Извлечение памяти происходит **до** начала реплики, а не внутри неё. В критическом контуре поиска по памяти нет.

### Телефония

Asterisk через ARI. Слой `node/telephony/` изолирует всё, что специфично для Asterisk, за интерфейсом:

```python
class TelephonyBackend(Protocol):
    async def place_call(self, number: str) -> CallHandle: ...
    async def audio_stream(self, call: CallHandle) -> AsyncIterator[bytes]: ...
    async def play(self, call: CallHandle, audio: AsyncIterator[bytes]) -> None: ...
    async def bridge(self, call: CallHandle, number: str) -> None: ...
```

`bridge` нужен для Reach: соединить пожилого человека с дочерью прямо во время звонка.

Второй бэкенд под Twilio пишется **только** как демонстрация взаимозаменяемости и не является путём по умолчанию.

### Профили железа

```
minimal:  whisper-small int8,  LLM 4B Q4,  Piper
target:   whisper-medium int8, LLM 8B Q4,  VibeVoice-Realtime
```

Профиль выбирается в конфиге, не автодетектом. Автодетект скрывает проблему, когда узел тихо деградировал.

---

## 4. Что уходит наружу

Единственный исходящий канал это алерт. Содержимое строго ограничено:

```json
{
  "level": "high",
  "kind": "fall_mention",
  "at": "2026-07-23T10:14:00+03:00",
  "quote": "одна короткая цитата",
  "open_url": "http://hearth.local/sessions/2026-07-23"
}
```

Полный транскрипт доступен только по локальному адресу. В сообщение он не попадает никогда, даже если получатель один.

---

## 5. Порядок сборки

Модули строятся снизу вверх, каждый проверяется отдельно:

1. `telephony` + `asr` + `tts`: эхо-бот, который повторяет сказанное. Меряем задержку без LLM.
2. `llm` в стриме: связный разговор, всё ещё без памяти.
3. `memory`: разговор со вчерашним контекстом.
4. `hearth-guard`: подключается до и после.
5. `hearth-watch` в фоновом контуре.
6. `alerts` и локальный веб-интерфейс.
7. `hearth-reach` и модуль смысла.

Каждый шаг заканчивается замером задержки. Регрессия по задержке ловится сразу, а не на седьмом шаге.
