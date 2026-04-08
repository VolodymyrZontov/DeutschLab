"""Base parser contracts."""

from typing import Protocol

from app.backend.models import ItemStats, TrainerConfig, TrainerItem


class TrainerDataParser(Protocol):
    """Parses trainer content file (data.txt)."""

    def parse(self, raw_text: str) -> tuple[TrainerConfig, list[TrainerItem]]:
        """Return parsed trainer configuration and items."""


class TrainerStatsParser(Protocol):
    """Parses trainer statistics file (stats.txt)."""

    def parse(self, raw_text: str) -> dict[str, ItemStats]:
        """Return parsed item statistics by item id."""

