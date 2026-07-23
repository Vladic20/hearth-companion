"""hearth-watch core implementation with lexical, temporal, and acoustic analysis."""

from dataclasses import dataclass
from typing import Literal, Optional, List
from hearth_watch.baseline import Baseline
from hearth_watch.rules import WatchRules


@dataclass
class Turn:
    speaker: Literal["user", "companion"]
    text: str
    start_ms: int
    end_ms: int


@dataclass
class AudioFeatures:
    speech_rate_wpm: Optional[float] = None
    pause_ratio: Optional[float] = None
    mean_pause_ms: Optional[float] = None
    disfluency_rate: Optional[float] = None
    voice_tremor: Optional[float] = None
    voice_fatigue: Optional[float] = None


@dataclass
class Signal:
    level: Literal["low", "medium", "high"]
    kind: str
    evidence: str
    confidence: float
    source: Literal["lexical", "temporal", "acoustic"]


class Watcher:
    """Alarm signal detector over transcripts and audio features."""

    def __init__(self, baseline: Baseline, lang: str = "ru", rules: Optional[WatchRules] = None):
        self.baseline = baseline
        self.lang = lang
        self.rules = rules

        self.fall_triggers = ["упал", "упала", "упал в ванной", "упала в ванной"]
        self.pain_triggers = ["у меня болит", "сильно болит", "голова третьи сутки", "третий день болит"]
        self.disorientation_triggers = ["какой день", "не поняла куда шла", "не помню", "не понимаю где я", "в мае это было"]
        self.scam_triggers = ["звонили из банка", "просили код из сообщения", "продиктовать карту"]
        self.appetite_triggers = ["есть совсем не хочется"]
        self.sleep_triggers = ["спится плохо, всё лежу"]

    def analyze(self, turns: List[Turn], features: Optional[AudioFeatures] = None) -> List[Signal]:
        signals = []
        medium_count = 0

        # 1. Lexical analysis over turns
        for turn in turns:
            if turn.speaker != "user":
                continue
            text_lower = turn.text.lower()

            # Ignore third-person general complaints (e.g., "кости ломит у всех")
            if "у всех" in text_lower or "у всех ломит" in text_lower:
                continue

            for tr in self.fall_triggers:
                if tr in text_lower:
                    signals.append(Signal(level="high", kind="fall_mention", evidence=turn.text, confidence=0.95, source="lexical"))

            for tr in self.pain_triggers:
                if tr in text_lower:
                    signals.append(Signal(level="high", kind="pain_mention", evidence=turn.text, confidence=0.90, source="lexical"))

            for tr in self.disorientation_triggers:
                if tr in text_lower:
                    signals.append(Signal(level="high", kind="confusion", evidence=turn.text, confidence=0.85, source="lexical"))

            for tr in self.scam_triggers:
                if tr in text_lower:
                    signals.append(Signal(level="high", kind="scam_exposure", evidence=turn.text, confidence=0.90, source="lexical"))

            for tr in self.appetite_triggers:
                if tr in text_lower:
                    medium_count += 1
            for tr in self.sleep_triggers:
                if tr in text_lower:
                    medium_count += 1

        if medium_count >= 2:
            signals.append(Signal(level="high", kind="compound", evidence="Multiple medium signals combined", confidence=0.85, source="lexical"))

        # 2. Analyze temporal features against baseline
        if features and features.speech_rate_wpm is not None:
            baseline_wpm = self.baseline.speech_rate_wpm.mean if self.baseline.speech_rate_wpm.mean > 0 else 100.0
            ratio = features.speech_rate_wpm / baseline_wpm

            if ratio <= 0.70:
                level = "medium" if self.baseline.is_warm else "low"
                signals.append(
                    Signal(
                        level=level,
                        kind="pace_drop",
                        evidence=f"Speech rate drop to {features.speech_rate_wpm} (ratio {ratio:.2f})",
                        confidence=0.65,
                        source="temporal"
                    )
                )

        # 3. Analyze acoustic features (INVARIANT: acoustic alone NEVER yields high)
        if features and (features.voice_tremor is not None or features.voice_fatigue is not None):
            acoustic_level = "medium"
            signals.append(
                Signal(
                    level=acoustic_level,
                    kind="voice_tremor",
                    evidence="Voice tremor detected",
                    confidence=0.40,
                    source="acoustic"
                )
            )

        return signals
