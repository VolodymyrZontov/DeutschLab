"""Models for per-item user statistics."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class ItemStats:
    """Statistics entry from stats.txt."""

    item_id: str
    shown: int = 0
    prep_correct: int = 0
    case_correct: int = 0
    full_correct: int = 0
    wrong: int = 0
    last_seen: Optional[datetime] = None

    def __post_init__(self) -> None:
        if not self.item_id.strip():
            raise ValueError("ItemStats.item_id must be non-empty")

        counters = (
            ("shown", self.shown),
            ("prep_correct", self.prep_correct),
            ("case_correct", self.case_correct),
            ("full_correct", self.full_correct),
            ("wrong", self.wrong),
        )
        for name, value in counters:
            if value < 0:
                raise ValueError(f"ItemStats.{name} must be >= 0")

        if self.prep_correct > self.shown:
            raise ValueError("ItemStats.prep_correct cannot exceed shown")
        if self.case_correct > self.shown:
            raise ValueError("ItemStats.case_correct cannot exceed shown")
        if self.full_correct > self.shown:
            raise ValueError("ItemStats.full_correct cannot exceed shown")
