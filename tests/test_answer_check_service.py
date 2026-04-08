"""Unit tests for answer check and stats update service."""

import unittest
from datetime import datetime
from typing import Dict, Optional

from app.backend.models import ItemStats, TrainerItem
from app.backend.services import AnswerCheckService


class InMemoryStatsRepository:
    def __init__(self, stats: Optional[Dict[str, ItemStats]] = None) -> None:
        self.stats = dict(stats or {})
        self.save_calls = 0

    def read_stats(self) -> Dict[str, ItemStats]:
        return dict(self.stats)

    def save_stats(self, stats: Dict[str, ItemStats]) -> None:
        self.save_calls += 1
        self.stats = dict(stats)


class AnswerCheckServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.service = AnswerCheckService()
        self.item = TrainerItem(
            id="vp_001",
            phrase="sich beschweren bei + Dat.",
            base="sich beschweren",
            preposition="bei",
            case="Dat",
            translation="жаловаться кому-то",
            example_de="Ich beschwere mich bei dem Chef.",
            example_ru="Я жалуюсь шефу.",
        )

    def test_evaluate_checks_preposition_and_case_independently(self) -> None:
        full = self.service.evaluate(self.item, selected_preposition="bei", selected_case="Dat")
        partial = self.service.evaluate(self.item, selected_preposition="bei", selected_case="Akk")
        wrong = self.service.evaluate(self.item, selected_preposition="auf", selected_case="Akk")

        self.assertTrue(full.preposition_correct)
        self.assertTrue(full.case_correct)
        self.assertTrue(full.full_correct)

        self.assertTrue(partial.preposition_correct)
        self.assertFalse(partial.case_correct)
        self.assertFalse(partial.full_correct)

        self.assertFalse(wrong.preposition_correct)
        self.assertFalse(wrong.case_correct)
        self.assertFalse(wrong.full_correct)

    def test_evaluate_supports_case_check_disabled(self) -> None:
        result = self.service.evaluate(
            self.item,
            selected_preposition="bei",
            selected_case=None,
            check_case=False,
        )

        self.assertTrue(result.preposition_correct)
        self.assertTrue(result.full_correct)
        self.assertFalse(result.case_checked)
        self.assertIsNone(result.case_correct)

    def test_update_stats_from_empty_for_full_correct_answer(self) -> None:
        result = self.service.evaluate(self.item, selected_preposition="bei", selected_case="Dat")

        updated = self.service.update_stats(
            current_stats=None,
            result=result,
            checked_at=datetime(2026, 4, 8, 12, 0, 0),
        )

        self.assertEqual(updated.shown, 1)
        self.assertEqual(updated.prep_correct, 1)
        self.assertEqual(updated.case_correct, 1)
        self.assertEqual(updated.full_correct, 1)
        self.assertEqual(updated.wrong, 0)
        self.assertEqual(updated.last_seen, datetime(2026, 4, 8, 12, 0, 0))

    def test_update_stats_for_partial_and_wrong_answers(self) -> None:
        base = ItemStats(
            item_id="vp_001",
            shown=5,
            prep_correct=3,
            case_correct=2,
            full_correct=2,
            wrong=3,
            last_seen=datetime(2026, 4, 8, 11, 0, 0),
        )

        partial = self.service.evaluate(self.item, selected_preposition="bei", selected_case="Akk")
        after_partial = self.service.update_stats(
            current_stats=base,
            result=partial,
            checked_at=datetime(2026, 4, 8, 12, 1, 0),
        )
        self.assertEqual(after_partial.shown, 6)
        self.assertEqual(after_partial.prep_correct, 4)
        self.assertEqual(after_partial.case_correct, 2)
        self.assertEqual(after_partial.full_correct, 2)
        self.assertEqual(after_partial.wrong, 4)

        wrong = self.service.evaluate(self.item, selected_preposition="auf", selected_case="Akk")
        after_wrong = self.service.update_stats(
            current_stats=after_partial,
            result=wrong,
            checked_at=datetime(2026, 4, 8, 12, 2, 0),
        )
        self.assertEqual(after_wrong.shown, 7)
        self.assertEqual(after_wrong.prep_correct, 4)
        self.assertEqual(after_wrong.case_correct, 2)
        self.assertEqual(after_wrong.full_correct, 2)
        self.assertEqual(after_wrong.wrong, 5)
        self.assertEqual(after_wrong.last_seen, datetime(2026, 4, 8, 12, 2, 0))

    def test_check_and_persist_saves_updated_stats_immediately(self) -> None:
        repository = InMemoryStatsRepository()

        result = self.service.check_and_persist(
            item=self.item,
            selected_preposition="bei",
            selected_case="Akk",
            repository=repository,
            checked_at=datetime(2026, 4, 8, 12, 3, 0),
        )

        self.assertTrue(result.preposition_correct)
        self.assertFalse(result.case_correct)
        self.assertEqual(repository.save_calls, 1)
        self.assertIn("vp_001", repository.stats)

        saved = repository.stats["vp_001"]
        self.assertEqual(saved.shown, 1)
        self.assertEqual(saved.prep_correct, 1)
        self.assertEqual(saved.case_correct, 0)
        self.assertEqual(saved.full_correct, 0)
        self.assertEqual(saved.wrong, 1)
        self.assertEqual(saved.last_seen, datetime(2026, 4, 8, 12, 3, 0))

    def test_check_and_persist_case_disabled_does_not_increment_case_correct(self) -> None:
        repository = InMemoryStatsRepository(
            {
                "vp_001": ItemStats(
                    item_id="vp_001",
                    shown=1,
                    prep_correct=0,
                    case_correct=0,
                    full_correct=0,
                    wrong=1,
                )
            }
        )

        result = self.service.check_and_persist(
            item=self.item,
            selected_preposition="bei",
            selected_case=None,
            check_case=False,
            repository=repository,
            checked_at=datetime(2026, 4, 8, 12, 4, 0),
        )

        self.assertFalse(result.case_checked)
        self.assertIsNone(result.case_correct)

        saved = repository.stats["vp_001"]
        self.assertEqual(saved.shown, 2)
        self.assertEqual(saved.prep_correct, 1)
        self.assertEqual(saved.case_correct, 0)
        self.assertEqual(saved.full_correct, 1)
        self.assertEqual(saved.wrong, 1)

    def test_check_and_persist_rejects_disabled_case_check_in_drill_mode(self) -> None:
        repository = InMemoryStatsRepository()

        with self.assertRaises(ValueError):
            self.service.check_and_persist(
                item=self.item,
                selected_preposition="bei",
                selected_case=None,
                check_case=False,
                mode="drill",
                repository=repository,
            )


if __name__ == "__main__":
    unittest.main()
