from dataclasses import dataclass
from enum import StrEnum

from app.models.support_request import SupportCategory, Urgency
from app.services.support_request_analyzer import (
    SupportRequestResult,
)


MIN_AUTOMATIC_CONFIDENCE = 0.75


class ReviewReason(StrEnum):
    LOW_CONFIDENCE = "low_confidence"
    HIGH_URGENCY = "high_urgency"
    UNKNOWN_CATEGORY = "unknown_category"
    REPAIRED_RESULT = "repaired_result"


@dataclass(frozen=True)
class SupportRequestDecision:
    result: SupportRequestResult
    requires_human_review: bool
    review_reasons: tuple[ReviewReason, ...]


print(type(ReviewReason.LOW_CONFIDENCE))