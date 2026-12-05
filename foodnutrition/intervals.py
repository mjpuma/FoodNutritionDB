"""Classify source observations without silently imputing missing values."""
from dataclasses import dataclass
from math import isfinite

@dataclass(frozen=True)
class Interval:
    lower: float | None
    upper: float | None
    status: str

def classify(amount, loq=None, *, zero_evidence=None):
    """zero_evidence must be a reviewed provenance reference, not a guessed food class."""
    if amount is None:
        return Interval(None, None, "missing")
    if not isfinite(amount) or amount < 0:
        raise ValueError("invalid nutrient amount")
    if loq is not None and (not isfinite(loq) or loq < 0):
        raise ValueError("invalid LOQ")
    if loq is not None and loq > 0:
        if amount == 0:
            return Interval(0., float(loq), "censored")
        if amount < loq:
            return Interval(None, None, "review_positive_below_loq")
    if amount == 0:
        if isinstance(zero_evidence, str) and zero_evidence.strip():
            return Interval(0., 0., "documented_zero")
        return Interval(None, None, "unresolved_zero")
    # Point value, not an uncertainty estimate or scientific approval.
    return Interval(float(amount), float(amount), "reported_positive")
