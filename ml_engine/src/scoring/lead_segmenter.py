"""Lead segmentation into High, Medium, and Low Potential categories."""

from __future__ import annotations


HIGH_POTENTIAL = "High Potential"
MEDIUM_POTENTIAL = "Medium Potential"
LOW_POTENTIAL = "Low Potential"


def categorize_lead_score(score: int | float) -> str:
    """Map a 0-100 lead score to its business priority segment.

    80-100: High Potential
    50-79:  Medium Potential
    0-49:   Low Potential
    """
    numeric_score = float(score)
    if numeric_score >= 80:
        return HIGH_POTENTIAL
    if numeric_score >= 50:
        return MEDIUM_POTENTIAL
    return LOW_POTENTIAL


def recommended_action_for_category(category: str) -> str:
    """Provide sales team follow-up guidance per lead segment."""
    if category == HIGH_POTENTIAL:
        return "Immediate counselor call within 15 minutes and priority demo scheduling."
    if category == MEDIUM_POTENTIAL:
        return "Schedule personalized follow-up email/WhatsApp and call within 24 hours."
    return "Enroll in automated nurture drip campaign and monitor re-engagement."
