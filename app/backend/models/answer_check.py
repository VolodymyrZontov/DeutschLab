"""Models for answer checking results."""

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class AnswerCheckResult:
    """Result of checking a user's answer for one trainer item."""

    item_id: str
    selected_preposition: str
    selected_case: Optional[str]
    case_checked: bool
    preposition_correct: bool
    case_correct: Optional[bool]
    full_correct: bool
    correct_preposition: str
    correct_case: str
