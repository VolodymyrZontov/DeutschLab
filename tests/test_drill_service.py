"""Unit tests for drill domain window and progression service."""

import unittest
from dataclasses import replace

from app.backend.models import AnswerCheckResult, DrillState, TrainerItem
from app.backend.services import DrillService


def _item(item_id: str) -> TrainerItem:
    return TrainerItem(
        id=item_id,
        phrase=f"{item_id} phrase",
        base=f"{item_id} base",
        preposition="bei",
        case="Dat",
        translation=f"{item_id} translation",
        example_de=f"{item_id} beispiel",
        example_ru=f"{item_id} пример",
    )


def _result(item_id: str, *, full_correct: bool = True, case_checked: bool = True) -> AnswerCheckResult:
    return AnswerCheckResult(
        item_id=item_id,
        selected_preposition="bei",
        selected_case="Dat",
        case_checked=case_checked,
        preposition_correct=full_correct,
        case_correct=full_correct if case_checked else None,
        full_correct=full_correct,
        correct_preposition="bei",
        correct_case="Dat",
    )


class InMemoryDrillRepo:
    def __init__(self, state: DrillState) -> None:
        self.state = state
        self.save_calls = 0

    def read_drill_state(self) -> DrillState:
        return self.state

    def save_drill_state(self, state: DrillState) -> None:
        self.save_calls += 1
        self.state = state


class DrillServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.service = DrillService()
        self.items = [_item(f"vp_{idx:03d}") for idx in range(1, 8)]  # 7 items

    def test_build_window_returns_exactly_five_items(self) -> None:
        state = DrillState(window_size=5, current_start_id="vp_002")

        window = self.service.build_window(self.items, state)

        self.assertEqual(len(window), 5)
        self.assertEqual([item.id for item in window], ["vp_002", "vp_003", "vp_004", "vp_005", "vp_006"])

    def test_build_window_wraps_cyclically_from_end(self) -> None:
        state = DrillState(window_size=5, current_start_id="vp_006")

        window = self.service.build_window(self.items, state)

        self.assertEqual([item.id for item in window], ["vp_006", "vp_007", "vp_001", "vp_002", "vp_003"])

    def test_failed_run_keeps_same_block_and_does_not_advance_state(self) -> None:
        repo = InMemoryDrillRepo(DrillState(window_size=5, current_start_id="vp_003"))
        before_window = self.service.load_window(self.items, repo)
        failed_results = [_result(item.id) for item in before_window]
        failed_results[2] = replace(failed_results[2], full_correct=False, preposition_correct=False, case_correct=False)

        state_after = self.service.finalize_run(self.items, failed_results, repo)
        after_window = self.service.load_window(self.items, repo)

        self.assertEqual(state_after.current_start_id, "vp_003")
        self.assertEqual([item.id for item in before_window], [item.id for item in after_window])
        self.assertEqual(repo.save_calls, 0)

    def test_perfect_run_advances_start_id_by_next_window(self) -> None:
        repo = InMemoryDrillRepo(DrillState(window_size=5, current_start_id="vp_003"))
        window = self.service.load_window(self.items, repo)
        perfect_results = [_result(item.id) for item in window]

        state_after = self.service.finalize_run(self.items, perfect_results, repo)

        # start index 2 + 5 -> index 0 (cyclic)
        self.assertEqual(state_after.current_start_id, "vp_001")
        self.assertEqual(repo.save_calls, 1)

    def test_perfect_run_requires_mandatory_case_check(self) -> None:
        repo = InMemoryDrillRepo(DrillState(window_size=5, current_start_id="vp_001"))
        window = self.service.load_window(self.items, repo)
        wrong_case_mode_results = [_result(item.id, case_checked=False) for item in window]

        state_after = self.service.finalize_run(self.items, wrong_case_mode_results, repo)

        self.assertEqual(state_after.current_start_id, "vp_001")
        self.assertEqual(repo.save_calls, 0)

    def test_load_window_normalizes_invalid_start_id_to_first_item(self) -> None:
        repo = InMemoryDrillRepo(DrillState(window_size=99, current_start_id="missing_id"))

        window = self.service.load_window(self.items, repo)

        self.assertEqual(window[0].id, "vp_001")
        self.assertEqual(repo.state.window_size, 5)
        self.assertEqual(repo.state.current_start_id, "vp_001")
        self.assertEqual(repo.save_calls, 1)


if __name__ == "__main__":
    unittest.main()
