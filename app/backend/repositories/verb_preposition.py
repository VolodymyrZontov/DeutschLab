"""File repository for the verb_preposition trainer."""

from __future__ import annotations

from pathlib import Path
from typing import Optional, Union

from app.backend.models import DrillState, ItemStats, TrainerConfig, TrainerItem
from app.backend.parsers import (
    VerbPrepositionDataParser,
    VerbPrepositionDrillStateParser,
    VerbPrepositionStatsParser,
)
from app.backend.repositories.base import (
    TrainerDrillStateRepository,
    TrainerReadRepository,
    TrainerStatsWriteRepository,
)


class VerbPrepositionFileRepository(
    TrainerReadRepository,
    TrainerStatsWriteRepository,
    TrainerDrillStateRepository,
):
    """File-based repository for `data/verb_preposition` files."""

    def __init__(
        self,
        data_dir: Union[str, Path] = "data/verb_preposition",
        data_parser: Optional[VerbPrepositionDataParser] = None,
        stats_parser: Optional[VerbPrepositionStatsParser] = None,
        drill_state_parser: Optional[VerbPrepositionDrillStateParser] = None,
    ) -> None:
        self._data_dir = Path(data_dir)
        self._data_file = self._data_dir / "data.txt"
        self._stats_file = self._data_dir / "stats.txt"
        self._drill_state_file = self._data_dir / "drill_state.txt"
        self._data_parser = data_parser or VerbPrepositionDataParser()
        self._stats_parser = stats_parser or VerbPrepositionStatsParser()
        self._drill_state_parser = drill_state_parser or VerbPrepositionDrillStateParser()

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

    def read_drill_state(self) -> DrillState:
        if not self._drill_state_file.exists():
            return self._default_drill_state()
        raw_text = self._drill_state_file.read_text(encoding="utf-8")
        return self._drill_state_parser.parse(raw_text)

    def save_drill_state(self, state: DrillState) -> None:
        self._data_dir.mkdir(parents=True, exist_ok=True)
        content = self._serialize_drill_state(state)
        self._drill_state_file.write_text(content, encoding="utf-8")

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

    def _serialize_drill_state(self, state: DrillState) -> str:
        return (
            "[DRILL]\n"
            f"window_size={state.window_size}\n"
            f"current_start_id={state.current_start_id}\n"
        )

    def _default_drill_state(self) -> DrillState:
        _, items = self.read_items()
        if not items:
            raise ValueError("Cannot derive default drill state from empty item list")
        return DrillState(window_size=5, current_start_id=items[0].id)
