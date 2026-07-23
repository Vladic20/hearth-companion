-- Схема хранилища узла Hearth
-- SQLite. Всё локально. Наружу не реплицируется.
--
-- Три уровня памяти:
--   profile / profile_fact   медленно меняется
--   episode                  что было в разговорах, поиск по эмбеддингам
--   commitment               обещания и просьбы, подтягиваются всегда
--
-- Аудио по умолчанию не хранится, см. ADR-009.

PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

-- ====================================================== согласие

CREATE TABLE consent (
    id                  INTEGER PRIMARY KEY,
    recorded_at         TEXT NOT NULL,
    method              TEXT NOT NULL,      -- 'voice'
    audio_path          TEXT,               -- путь к записи согласия
    scope               TEXT NOT NULL,      -- json: что разрешено
    revoked_at          TEXT,
    last_reminder_at    TEXT
);
-- Узел не делает звонков, пока нет активной записи. См. T-050.

-- ====================================================== профиль

CREATE TABLE profile (
    id                  INTEGER PRIMARY KEY CHECK (id = 1),
    name                TEXT NOT NULL,
    phone               TEXT NOT NULL,
    lang                TEXT NOT NULL DEFAULT 'ru',
    birth_year          INTEGER,
    created_at          TEXT NOT NULL,
    updated_at          TEXT NOT NULL
);

CREATE TABLE profile_fact (
    id                  INTEGER PRIMARY KEY,
    kind                TEXT NOT NULL,      -- 'family' | 'biography' | 'interest'
                                            -- | 'competency' | 'avoid'
    key                 TEXT,
    value               TEXT NOT NULL,
    confidence          REAL NOT NULL DEFAULT 1.0,
    source              TEXT NOT NULL,      -- 'setup' | 'conversation'
    session_id          INTEGER REFERENCES session(id),
    created_at          TEXT NOT NULL,
    updated_at          TEXT NOT NULL
);
CREATE INDEX idx_profile_fact_kind ON profile_fact(kind);

-- kind = 'avoid' это персональные запреты, мержатся поверх
-- data/forbidden_topics.yaml как personal_overrides

-- ====================================================== контакты

CREATE TABLE contact (
    id                  INTEGER PRIMARY KEY,
    name                TEXT NOT NULL,
    relation            TEXT,
    phone               TEXT,
    channel             TEXT NOT NULL,      -- 'phone' | 'in_person' | 'unknown'
    is_alert_recipient  INTEGER NOT NULL DEFAULT 0,
    alert_levels        TEXT,               -- json: ["high"]
    digest_frequency    TEXT,               -- 'weekly' | null
    created_at          TEXT NOT NULL
);

CREATE TABLE human_contact_event (
    id                  INTEGER PRIMARY KEY,
    contact_id          INTEGER REFERENCES contact(id),
    occurred_at         TEXT NOT NULL,
    duration_minutes    REAL,
    initiated_by        TEXT,               -- 'user' | 'contact' | 'companion_nudge'
    confirmed           INTEGER NOT NULL DEFAULT 0,
    source              TEXT NOT NULL,      -- 'bridge' | 'self_reported'
    session_id          INTEGER REFERENCES session(id)
);
CREATE INDEX idx_hce_occurred ON human_contact_event(occurred_at);

-- Основа метрики human_contact_rate, главной метрики продукта.

-- ====================================================== сессии

CREATE TABLE session (
    id                  INTEGER PRIMARY KEY,
    started_at          TEXT NOT NULL,
    ended_at            TEXT,
    outcome             TEXT NOT NULL,      -- 'completed' | 'not_answered'
                                            -- | 'user_hangup' | 'error'
    duration_seconds    REAL,
    turns_count         INTEGER,
    profile_used        TEXT,               -- 'minimal' | 'target'
    latency_p50_ms      REAL,
    latency_p95_ms      REAL,
    audio_path          TEXT                -- null по умолчанию, см. ADR-009
);
CREATE INDEX idx_session_started ON session(started_at);

CREATE TABLE turn (
    id                  INTEGER PRIMARY KEY,
    session_id          INTEGER NOT NULL REFERENCES session(id) ON DELETE CASCADE,
    idx                 INTEGER NOT NULL,
    speaker             TEXT NOT NULL,      -- 'user' | 'companion'
    text                TEXT NOT NULL,
    start_ms            INTEGER NOT NULL,
    end_ms              INTEGER NOT NULL,
    latency_ms          REAL,               -- только для companion
    guard_action        TEXT                -- 'pass' | 'redirect' | 'block' | 'escalate'
);
CREATE INDEX idx_turn_session ON turn(session_id, idx);

-- ====================================================== память

CREATE TABLE episode (
    id                  INTEGER PRIMARY KEY,
    session_id          INTEGER REFERENCES session(id) ON DELETE CASCADE,
    summary             TEXT NOT NULL,
    topics              TEXT,               -- json список
    occurred_at         TEXT NOT NULL,
    salience            REAL NOT NULL DEFAULT 0.5
);
CREATE INDEX idx_episode_occurred ON episode(occurred_at);

CREATE TABLE episode_embedding (
    episode_id          INTEGER PRIMARY KEY REFERENCES episode(id) ON DELETE CASCADE,
    vector              BLOB NOT NULL,      -- float32 x 384, MiniLM multilingual
    model               TEXT NOT NULL,
    dim                 INTEGER NOT NULL DEFAULT 384
);
-- Поиск топ-k косинусом. Извлечение до начала реплики,
-- в критическом контуре поиска нет.

CREATE TABLE commitment (
    id                  INTEGER PRIMARY KEY,
    text                TEXT NOT NULL,
    kind                TEXT NOT NULL,      -- 'user_promised' | 'user_asked_remind'
    due_at              TEXT,
    created_session_id  INTEGER REFERENCES session(id),
    status              TEXT NOT NULL DEFAULT 'open',  -- 'open' | 'done' | 'dropped'
    resolved_at         TEXT
);
CREATE INDEX idx_commitment_status ON commitment(status);
-- Подтягивается всегда, а не по релевантности. Отдельно от episode
-- именно поэтому.

-- ====================================================== baseline

CREATE TABLE baseline (
    id                  INTEGER PRIMARY KEY CHECK (id = 1),
    samples             INTEGER NOT NULL DEFAULT 0,
    is_warm             INTEGER NOT NULL DEFAULT 0,
    updated_at          TEXT NOT NULL
);

CREATE TABLE baseline_metric (
    id                  INTEGER PRIMARY KEY,
    metric              TEXT NOT NULL,      -- 'speech_rate_wpm' | 'pause_ratio'
                                            -- | 'turn_length_words'
                                            -- | 'lexical_diversity'
    mean                REAL NOT NULL,
    variance            REAL NOT NULL,
    n                   INTEGER NOT NULL,
    window_start        TEXT NOT NULL,
    updated_at          TEXT NOT NULL,
    UNIQUE(metric)
);
-- Персональная норма. Никаких популяционных порогов. См. ADR-003.

CREATE TABLE session_metric (
    session_id          INTEGER NOT NULL REFERENCES session(id) ON DELETE CASCADE,
    metric              TEXT NOT NULL,
    value               REAL NOT NULL,
    deviation_ratio     REAL,               -- value / baseline.mean
    PRIMARY KEY (session_id, metric)
);

-- ====================================================== сигналы

CREATE TABLE signal (
    id                  INTEGER PRIMARY KEY,
    session_id          INTEGER REFERENCES session(id) ON DELETE CASCADE,
    level               TEXT NOT NULL,      -- 'low' | 'medium' | 'high'
    kind                TEXT NOT NULL,
    source              TEXT NOT NULL,      -- 'lexical' | 'temporal' | 'acoustic'
    evidence            TEXT,
    confidence          REAL NOT NULL,
    detected_at         TEXT NOT NULL,
    suppressed_by_user  INTEGER NOT NULL DEFAULT 0,
    suppression_reason  TEXT
);
CREATE INDEX idx_signal_level ON signal(level, detected_at);

-- suppressed_by_user отражает право скрыть из ТЗ 4.8.
-- Работает для low и medium. Для high игнорируется,
-- о чём человек предупреждён заранее. См. T-051.

CREATE TABLE alert (
    id                  INTEGER PRIMARY KEY,
    signal_id           INTEGER NOT NULL REFERENCES signal(id) ON DELETE CASCADE,
    contact_id          INTEGER NOT NULL REFERENCES contact(id),
    channel             TEXT NOT NULL,      -- 'telegram' | 'sms'
    sent_at             TEXT,
    delivered_at        TEXT,
    delay_seconds       REAL,
    payload             TEXT NOT NULL       -- json, транскрипта в нём нет
);
CREATE INDEX idx_alert_sent ON alert(sent_at);

-- ====================================================== смысл

CREATE TABLE opportunity (
    id                  INTEGER PRIMARY KEY,
    title               TEXT NOT NULL,
    needed_competency   TEXT NOT NULL,
    description         TEXT,
    contact_info        TEXT,
    source              TEXT,
    active              INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE contribution (
    id                  INTEGER PRIMARY KEY,
    opportunity_id      INTEGER REFERENCES opportunity(id),
    proposed_at         TEXT NOT NULL,
    accepted            INTEGER,
    completed_at        TEXT,
    session_id          INTEGER REFERENCES session(id)
);

CREATE TABLE oral_history (
    id                  INTEGER PRIMARY KEY,
    title               TEXT,
    text                TEXT NOT NULL,
    session_ids         TEXT,               -- json список
    created_at          TEXT NOT NULL,
    exported_at         TEXT
);

-- ====================================================== удаление

-- Полное удаление данных выполняется одной операцией из локального
-- интерфейса. См. T-052. После неё в базе не остаётся ни одной строки
-- с содержимым: turn, episode, oral_history, signal.evidence,
-- alert.payload, все аудиофайлы.
-- Остаётся только агрегированная статистика без текста, и то опционально.

CREATE VIEW v_content_tables AS
    SELECT 'turn' AS t UNION ALL
    SELECT 'episode' UNION ALL
    SELECT 'episode_embedding' UNION ALL
    SELECT 'commitment' UNION ALL
    SELECT 'oral_history' UNION ALL
    SELECT 'signal' UNION ALL
    SELECT 'alert' UNION ALL
    SELECT 'profile_fact' UNION ALL
    SELECT 'consent';
-- Используется тестом полноты удаления.
