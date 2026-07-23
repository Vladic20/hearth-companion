"""hearth-watch package."""

from hearth_watch.baseline import Baseline, RunningStat
from hearth_watch.rules import WatchRules, WatchRulesError
from hearth_watch.watcher import Watcher, Turn, AudioFeatures, Signal

__all__ = ["Baseline", "RunningStat", "WatchRules", "WatchRulesError", "Watcher", "Turn", "AudioFeatures", "Signal"]
__version__ = "0.1.0"
