"""Unit tests for block selection domain service."""

import unittest
from datetime import datetime
from random import Random

from app.backend.models import ItemStats, SessionBlockConfig, TrainerItem
from app.backend.services import BlockSelectionService


def _item(item_id: str, preposition: str = "bei", item_case: str = "Dat") -> TrainerItem:
    return TrainerItem(
        id=item_id,
        phrase=f"{item_id} phrase",
        base=f"{item_id} base",
        preposition=preposition,
        case=item_case,
        translation=f"{item_id} translation",
        example_de=f"{item_id} beispiel",
        example_ru=f"{item_id} пример",
    )


class BlockSelectionServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.items = [
            _item("vp_001"),
            _item("vp_002", preposition="auf", item_case="Akk"),
            _item("vp_003", preposition="mit"),
            _item("vp_004", preposition="an", item_case="Akk"),
        ]

    def test_regular_mode_returns_block_without_duplicates(self) -> None:
        service = BlockSelectionService(rng=Random(11))
        config = SessionBlockConfig(mode="random", problem_mode=False, block_size=3)

        block = service.build_block(config=config, items=self.items, stats_by_id={})

        self.assertEqual(len(block), 3)
        self.assertEqual(len({item.id for item in block}), 3)

    def test_regular_mode_handles_large_block_size(self) -> None:
        service = BlockSelectionService(rng=Random(11))
        config = SessionBlockConfig(mode="test", problem_mode=False, block_size=10)

        block = service.build_block(config=config, items=self.items, stats_by_id={})

        self.assertEqual([item.id for item in block], [item.id for item in self.items])

    def test_problem_mode_applies_sorting_with_tie_breakers(self) -> None:
        service = BlockSelectionService()
        config = SessionBlockConfig(mode="random", problem_mode=True, block_size=4)
        stats = {
            "vp_001": ItemStats(
                item_id="vp_001",
                shown=10,
                prep_correct=5,
                case_correct=5,
                full_correct=5,  # ratio 0.5
                wrong=5,
                last_seen=datetime(2026, 4, 8, 11, 0, 0),
            ),
            "vp_002": ItemStats(
                item_id="vp_002",
                shown=10,
                prep_correct=4,
                case_correct=4,
                full_correct=2,  # ratio 0.2
                wrong=5,
                last_seen=datetime(2026, 4, 8, 10, 0, 0),
            ),
            "vp_003": ItemStats(
                item_id="vp_003",
                shown=10,
                prep_correct=4,
                case_correct=4,
                full_correct=2,  # ratio 0.2 (tie with vp_002)
                wrong=5,
                last_seen=datetime(2026, 4, 8, 9, 0, 0),  # older -> first
            ),
            "vp_004": ItemStats(
                item_id="vp_004",
                shown=8,
                prep_correct=7,
                case_correct=7,
                full_correct=7,
                wrong=1,
                last_seen=datetime(2026, 4, 8, 8, 0, 0),
            ),
        }

        block = service.build_block(config=config, items=self.items, stats_by_id=stats)

        self.assertEqual([item.id for item in block], ["vp_003", "vp_002", "vp_001", "vp_004"])

    def test_problem_mode_fills_missing_candidates_by_data_order(self) -> None:
        service = BlockSelectionService()
        config = SessionBlockConfig(mode="random", problem_mode=True, block_size=3)
        stats = {
            "vp_003": ItemStats(
                item_id="vp_003",
                shown=5,
                prep_correct=1,
                case_correct=1,
                full_correct=1,
                wrong=4,
                last_seen=datetime(2026, 4, 8, 9, 0, 0),
            ),
        }

        block = service.build_block(config=config, items=self.items, stats_by_id=stats)

        self.assertEqual([item.id for item in block], ["vp_003", "vp_001", "vp_002"])
        self.assertEqual(len({item.id for item in block}), 3)

    def test_problem_mode_without_stats_uses_data_order(self) -> None:
        service = BlockSelectionService()
        config = SessionBlockConfig(mode="test", problem_mode=True, block_size=2)

        block = service.build_block(config=config, items=self.items, stats_by_id={})

        self.assertEqual([item.id for item in block], ["vp_001", "vp_002"])

    def test_legacy_learn_mode_is_aliased_to_random(self) -> None:
        config = SessionBlockConfig(mode="learn", problem_mode=False, block_size=2)
        self.assertEqual(config.mode, "random")

    def test_drill_mode_is_supported_by_session_config(self) -> None:
        config = SessionBlockConfig(mode="drill", problem_mode=False, block_size=5)
        self.assertEqual(config.mode, "drill")

    def test_block_selection_rejects_drill_mode(self) -> None:
        service = BlockSelectionService()
        config = SessionBlockConfig(mode="drill", problem_mode=False, block_size=5)

        with self.assertRaises(ValueError):
            service.build_block(config=config, items=self.items, stats_by_id={})


if __name__ == "__main__":
    unittest.main()
