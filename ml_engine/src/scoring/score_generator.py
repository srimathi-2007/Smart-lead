"""Lead score generation (0-100 scale)."""

from __future__ import annotations

import numpy as np


def probability_to_score(probability: float) -> int:
    """Convert a conversion probability [0.0, 1.0] into an integer score [0, 100]."""
    clamped = max(0.0, min(1.0, float(probability)))
    return int(round(clamped * 100))


def batch_probabilities_to_scores(probabilities: np.ndarray) -> list[int]:
    """Convert an array of probabilities into integer lead scores in [0, 100]."""
    return [probability_to_score(float(p)) for p in probabilities]
