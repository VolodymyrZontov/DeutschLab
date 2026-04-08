"""Services for checking user answers and updating stats."""

from datetime import datetime
from typing import Dict, Optional, Protocol

from app.backend.models import AnswerCheckResult, ItemStats, TrainerItem


class StatsRepository(Protocol):
    """Repository contract required by answer checking flow."""

    def read_stats(self) -> Dict[str, ItemStats]:
        ...

    def save_stats(self, stats: Dict[str, ItemStats]) -> None:
        ...


class AnswerCheckService:
    """Checks answers and updates item statistics."""

    def evaluate(
        self,
        item: TrainerItem,
        selected_preposition: str,
        selected_case: Optional[str],
        check_case: bool = True,
    ) -> AnswerCheckResult:
        """Pure answer evaluation without side effects."""
        preposition_correct = selected_preposition == item.preposition
        case_correct: Optional[bool] = None
        if check_case:
            case_correct = selected_case == item.case
            full_correct = preposition_correct and bool(case_correct)
        else:
            full_correct = preposition_correct

        return AnswerCheckResult(
            item_id=item.id,
            selected_preposition=selected_preposition,
            selected_case=selected_case,
            case_checked=check_case,
            preposition_correct=preposition_correct,
            case_correct=case_correct,
            full_correct=full_correct,
            correct_preposition=item.preposition,
            correct_case=item.case,
        )

    def update_stats(
        self,
        current_stats: Optional[ItemStats],
        result: AnswerCheckResult,
        checked_at: Optional[datetime] = None,
    ) -> ItemStats:
        """Pure statistics update for a single check result."""
        now = checked_at or datetime.now()
        base = current_stats or ItemStats(item_id=result.item_id)
        if base.item_id != result.item_id:
            raise ValueError("Stats item_id does not match the checked result item_id")

        shown = base.shown + 1
        prep_correct = base.prep_correct + int(result.preposition_correct)
        case_correct = base.case_correct + int(bool(result.case_checked and result.case_correct))
        full_correct = base.full_correct + int(result.full_correct)
        wrong = base.wrong + int(not result.full_correct)

        return ItemStats(
            item_id=result.item_id,
            shown=shown,
            prep_correct=prep_correct,
            case_correct=case_correct,
            full_correct=full_correct,
            wrong=wrong,
            last_seen=now,
        )

    def check_and_persist(
        self,
        item: TrainerItem,
        selected_preposition: str,
        selected_case: Optional[str],
        repository: StatsRepository,
        check_case: bool = True,
        mode: str = "random",
        checked_at: Optional[datetime] = None,
    ) -> AnswerCheckResult:
        """Evaluate answer, update stats, and persist them immediately."""
        if mode == "drill" and not check_case:
            raise ValueError("Drill mode requires case check to be enabled")
        result = self.evaluate(
            item=item,
            selected_preposition=selected_preposition,
            selected_case=selected_case,
            check_case=check_case,
        )
        stats_map: Dict[str, ItemStats] = repository.read_stats()
        updated_item_stats = self.update_stats(
            current_stats=stats_map.get(item.id),
            result=result,
            checked_at=checked_at,
        )
        stats_map[item.id] = updated_item_stats
        repository.save_stats(stats_map)
        return result
