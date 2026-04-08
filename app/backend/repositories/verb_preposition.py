"""File repository for the verb_preposition trainer."""

from __future__ import annotations

from pathlib import Path
from typing import Optional, Union

from app.backend.models import ItemStats, TrainerConfig, TrainerItem
from app.backend.parsers import VerbPrepositionDataParser, VerbPrepositionStatsParser
from app.backend.repositories.base import TrainerReadRepository, TrainerStatsWriteRepository


class VerbPrepositionFileRepository(TrainerReadRepository, TrainerStatsWriteRepository):
    """File-based repository for `data/verb_preposition` files."""

    def __init__(
        self,
        data_dir: Union[str, Path] = "data/verb_preposition",
        data_parser: Optional[VerbPrepositionDataParser] = None,
        stats_parser: Optional[VerbPrepositionStatsParser] = None,
    ) -> None:
        self._data_dir = Path(data_dir)
        self._data_file = self._data_dir / "data.txt"
        self._stats_file = self._data_dir / "stats.txt"
        self._data_parser = data_parser or VerbPrepositionDataParser()
        self._stats_parser = stats_parser or VerbPrepositionStatsParser()

    def read_items(self) -> tuple[TrainerConfig, list[TrainerItem]]:
        raw_text = self._data_file.read_text(encoding="utf-8")
        return self._data_parser.parse(raw_text)

    def read_stats(self) -> dict[str, ItemStats]:
        if not self._stats_file.exists():
            return {}
        raw_text = self._stats_file.read_text(encoding="utf-8")
        return self._stats_parser.parse(raw_text)

    def save_stats(self, stats: dict[str, ItemStats]) -> None:
        self._data_dir.mkdir(parents=True, exist_ok=True)
        content = self._serialize_stats(stats)
        self._stats_file.write_text(content, encoding="utf-8")

    def _serialize_stats(self, stats: dict[str, ItemStats]) -> str:
        lines = ["[STATS]"]

        for item_id in sorted(stats):
            item = stats[item_id]
            if item.item_id != item_id:
                raise ValueError(
                    f"Stats dictionary key '{item_id}' does not match item.item_id '{item.item_id}'"
                )
            last_seen = item.last_seen.isoformat() if item.last_seen else ""
            lines.append(
                " | ".join(
                    [
                        item.item_id,
                        f"shown={item.shown}",
                        f"prep_correct={item.prep_correct}",
                        f"case_correct={item.case_correct}",
                        f"full_correct={item.full_correct}",
                        f"wrong={item.wrong}",
                        f"last_seen={last_seen}",
                    ]
                )
            )

        return "\n".join(lines) + "\n"
