"""Base repository contracts."""

from typing import Protocol

from app.backend.models import DrillState, ItemStats, TrainerConfig, TrainerItem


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


class TrainerDrillStateRepository(Protocol):
    """Reads and writes drill progress state."""

    def read_drill_state(self) -> DrillState:
        """Load persisted drill state or default state if file is missing."""

    def save_drill_state(self, state: DrillState) -> None:
        """Persist drill state in storage format."""
