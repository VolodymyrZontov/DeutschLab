"""Base repository contracts."""

from typing import Protocol

from app.backend.models import ItemStats, TrainerConfig, TrainerItem


class TrainerReadRepository(Protocol):
    """Reads trainer data and statistics from storage."""

    def read_items(self) -> tuple[TrainerConfig, list[TrainerItem]]:
        """Load trainer configuration and item list."""

    def read_stats(self) -> dict[str, ItemStats]:
        """Load item statistics keyed by item id."""


class TrainerStatsWriteRepository(Protocol):
    """Persists trainer statistics."""

    def save_stats(self, stats: dict[str, ItemStats]) -> None:
        """Persist statistics in storage format."""

