"""Loading and saving the top-3 scores of every game mode."""

import json

from .settings import MODES, SCORES_FILE


def _clean_scores(values):
    try:
        scores = [int(v) for v in values][:3]
    except (ValueError, TypeError):
        scores = []
    return scores + [0] * (3 - len(scores))


def load_highscores():
    result = {mode.id: [0, 0, 0] for mode in MODES}
    try:
        with open(SCORES_FILE, "r") as f:
            entry = json.load(f)[0]
        for mode in MODES:
            result[mode.id] = _clean_scores(entry.get(mode.id, []))
    except (OSError, ValueError, IndexError, KeyError, TypeError, AttributeError):
        pass
    return result


def save_highscores(highscores):
    try:
        with open(SCORES_FILE, "w") as f:
            json.dump([highscores], f)
    except OSError:
        pass
