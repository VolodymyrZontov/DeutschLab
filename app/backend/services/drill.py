"""Domain service for drill window selection and progression."""

from __future__ import annotations

from typing import Protocol, Sequence

from app.backend.models import AnswerCheckResult, DrillState, TrainerItem

DRILL_WINDOW_SIZE = 5


class DrillStateRepository(Protocol):
    """Repository contract required by drill progression flow."""

    def read_drill_state(self) -> DrillState:
        ...

    def save_drill_state(self, state: DrillState) -> None:
        ...


class DrillService:
    """Builds fixed drill windows and advances persisted drill state."""

    def build_window(self, items: Sequence[TrainerItem], state: DrillState) -> list[TrainerItem]:
        """Return a fixed-size cyclic window for the current drill start id."""
        items_list = list(items)
        if not items_list:
            return []

        start_index = self._resolve_start_index(items_list, state.current_start_id)
        return [
            items_list[(start_index + offset) % len(items_list)]
            for offset in range(DRILL_WINDOW_SIZE)
        ]

    def load_window(self, items: Sequence[TrainerItem], repository: DrillStateRepository) -> list[TrainerItem]:
        """Load current drill state from repository and build its window."""
        state = repository.read_drill_state()
        normalized_state = self._normalize_state(items, state)
        if normalized_state != state:
            repository.save_drill_state(normalized_state)
        return self.build_window(items, normalized_state)

    def finalize_run(
        self,
        items: Sequence[TrainerItem],
        results: Sequence[AnswerCheckResult],
        repository: DrillStateRepository,
    ) -> DrillState:
        """
        Advance persisted drill state only after a full perfect run.

        A run is considered perfect when:
        - exactly 5 answers were checked,
        - all of them are fully correct,
        - case check was enabled for every answer.
        """
        current_state = self._normalize_state(items, repository.read_drill_state())

        if not self.is_perfect_run(results):
            return current_state

        next_state = self._advance_state(items, current_state)
        if next_state != current_state:
            repository.save_drill_state(next_state)
        return next_state

    def is_perfect_run(self, results: Sequence[AnswerCheckResult]) -> bool:
        """Return True only when a full drill run is fully correct with mandatory case checks."""
        if len(results) != DRILL_WINDOW_SIZE:
            return False
        return all(result.case_checked and result.full_correct for result in results)

    def _advance_state(self, items: Sequence[TrainerItem], state: DrillState) -> DrillState:
        items_list = list(items)
        if not items_list:
            return state

        start_index = self._resolve_start_index(items_list, state.current_start_id)
        next_index = (start_index + DRILL_WINDOW_SIZE) % len(items_list)
        return DrillState(window_size=DRILL_WINDOW_SIZE, current_start_id=items_list[next_index].id)

    def _normalize_state(self, items: Sequence[TrainerItem], state: DrillState) -> DrillState:
        items_list = list(items)
        if not items_list:
            return DrillState(window_size=DRILL_WINDOW_SIZE, current_start_id=state.current_start_id)

        valid_ids = {item.id for item in items_list}
        normalized_start_id = state.current_start_id if state.current_start_id in valid_ids else items_list[0].id
        return DrillState(window_size=DRILL_WINDOW_SIZE, current_start_id=normalized_start_id)

    def _resolve_start_index(self, items: Sequence[TrainerItem], start_id: str) -> int:
        for index, item in enumerate(items):
            if item.id == start_id:
                return index
        return 0
