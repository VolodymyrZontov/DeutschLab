"""Services for selecting exercise blocks."""

import random
from datetime import datetime
from typing import Dict, List, Optional, Sequence

from app.backend.models import ItemStats, SessionBlockConfig, TrainerItem


class BlockSelectionService:
    """Builds exercise blocks for normal and problem modes."""

    def __init__(self, rng: Optional[random.Random] = None) -> None:
        self._rng = rng or random.Random()

    def build_block(
        self,
        config: SessionBlockConfig,
        items: Sequence[TrainerItem],
        stats_by_id: Dict[str, ItemStats],
    ) -> List[TrainerItem]:
        """Return a new block according to mode flags and selection rules."""
        if config.mode == "drill":
            raise ValueError("Drill mode is handled by DrillService, not BlockSelectionService")
        if config.problem_mode:
            return self._build_problem_block(items=items, stats_by_id=stats_by_id, block_size=config.block_size)
        return self._build_regular_block(items=items, block_size=config.block_size)

    def _build_regular_block(self, items: Sequence[TrainerItem], block_size: int) -> List[TrainerItem]:
        items_list = list(items)
        if not items_list:
            return []
        if block_size >= len(items_list):
            return items_list
        return self._rng.sample(items_list, block_size)

    def _build_problem_block(
        self,
        items: Sequence[TrainerItem],
        stats_by_id: Dict[str, ItemStats],
        block_size: int,
    ) -> List[TrainerItem]:
        items_list = list(items)
        if not items_list:
            return []

        limit = min(block_size, len(items_list))
        selected: List[TrainerItem] = []
        selected_ids = set()

        ranked_candidates = sorted(
            (item for item in items_list if item.id in stats_by_id),
            key=lambda item: self._problem_sort_key(stats_by_id[item.id]),
        )

        for item in ranked_candidates:
            if len(selected) >= limit:
                break
            selected.append(item)
            selected_ids.add(item.id)

        # Fill missing slots by the original data.txt order.
        if len(selected) < limit:
            for item in items_list:
                if item.id in selected_ids:
                    continue
                selected.append(item)
                selected_ids.add(item.id)
                if len(selected) >= limit:
                    break

        return selected

    def _problem_sort_key(self, stats: ItemStats) -> tuple:
        # shown=0 is treated as an unknown quality score and is sent to the bottom.
        ratio = float("inf") if stats.shown == 0 else stats.full_correct / stats.shown
        # Older items should go first; None is treated as very old.
        last_seen = stats.last_seen or datetime.min

        # wrong descending -> negative, ratio ascending, last_seen ascending (older first)
        return (-stats.wrong, ratio, last_seen)
