"""Flask application factory for DeutschLab HTTP API."""

import random
from typing import Any, Dict, Optional

from flask import Flask, jsonify, request

from app.backend.models import SessionBlockConfig
from app.backend.parsers import ValidationError
from app.backend.repositories import VerbPrepositionFileRepository
from app.backend.services import AnswerCheckService, BlockSelectionService, DrillService
from app.backend.services.drill import DRILL_WINDOW_SIZE

TRAINER_ID = "verb_preposition"


def create_app(data_dir: str = "data/verb_preposition") -> Flask:
    """Create configured Flask app for local usage."""
    app = Flask(__name__)
    repository = VerbPrepositionFileRepository(data_dir=data_dir)
    block_selection_service = BlockSelectionService()
    answer_check_service = AnswerCheckService()
    drill_service = DrillService()
    randomizer = random.Random()
    active_drill_run: Dict[str, Any] = {}

    def _json_error(message: str, status_code: int, details: Optional[str] = None) -> Any:
        payload: Dict[str, Any] = {"error": message}
        if details:
            payload["details"] = details
        return jsonify(payload), status_code

    def _build_preposition_options(correct_preposition: str, all_choices: list[str]) -> list[str]:
        distractor_pool = [choice for choice in all_choices if choice != correct_preposition]
        distractors_count = 2 if len(distractor_pool) >= 2 else len(distractor_pool)
        picked = randomizer.sample(distractor_pool, k=distractors_count)
        result = [correct_preposition, *picked]
        randomizer.shuffle(result)
        return result

    @app.after_request
    def add_cors_headers(response: Any) -> Any:
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type"
        response.headers["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS"
        return response

    @app.get("/api/trainers")
    def get_trainers() -> Any:
        return jsonify(
            {
                "trainers": [
                    {
                        "id": TRAINER_ID,
                        "title": "Verb + Preposition",
                        "tab": "verb_preposition",
                    }
                ]
            }
        )

    @app.get("/api/trainers/<trainer_id>/config")
    def get_trainer_config(trainer_id: str) -> Any:
        if trainer_id != TRAINER_ID:
            return _json_error("Trainer not found", 404, details=trainer_id)

        trainer_config, _ = repository.read_items()
        payload: Dict[str, Any] = {
            "trainer": {
                "id": TRAINER_ID,
                "title": "Verb + Preposition",
            },
            "config": {
                "choices": list(trainer_config.choices),
                "cases": ["Dat", "Akk"],
                "modes": ["random", "test", "drill"],
                "supports_problem_mode": True,
                "version": trainer_config.version,
            },
        }
        return jsonify(payload)

    @app.post("/api/trainers/<trainer_id>/blocks")
    def create_block(trainer_id: str) -> Any:
        if trainer_id != TRAINER_ID:
            return _json_error("Trainer not found", 404, details=trainer_id)

        body = request.get_json(silent=True) or {}
        mode = body.get("mode")
        problem_mode = bool(body.get("problem_mode", False))
        block_size = body.get("block_size")

        if mode is None:
            return _json_error("Invalid request", 400, details="mode is required")
        if mode != "drill" and block_size is None:
            return _json_error("Invalid request", 400, details="mode and block_size are required")
        if mode != "drill" and not isinstance(block_size, int):
            return _json_error("Invalid request", 400, details="block_size must be integer")
        if mode == "drill":
            if problem_mode:
                return _json_error("Validation error", 400, details="problem_mode is not supported in drill mode")
            block_size = DRILL_WINDOW_SIZE

        try:
            block_config = SessionBlockConfig(mode=mode, problem_mode=problem_mode, block_size=block_size)
        except ValueError as exc:
            return _json_error("Validation error", 400, details=str(exc))

        trainer_config, items = repository.read_items()

        if block_config.mode == "drill":
            drill_state = repository.read_drill_state()
            block_items = drill_service.build_window(items=items, state=drill_state)
            active_drill_run.clear()
            active_drill_run.update(
                {
                    "window_ids": [item.id for item in block_items],
                    "results": [],
                    "next_index": 0,
                    "current_start_id": drill_state.current_start_id,
                    "window_size": DRILL_WINDOW_SIZE,
                }
            )
            return jsonify(
                {
                    "trainer_id": TRAINER_ID,
                    "mode": block_config.mode,
                    "problem_mode": block_config.problem_mode,
                    "block_size": block_config.block_size,
                    "total_items": len(block_items),
                    "items": [
                        {
                            "id": item.id,
                            "base": item.base,
                            "translation": item.translation,
                            "preposition_options": _build_preposition_options(
                                correct_preposition=item.preposition,
                                all_choices=list(trainer_config.choices),
                            ),
                        }
                        for item in block_items
                    ],
                    "drill": {
                        "window_size": DRILL_WINDOW_SIZE,
                        "current_start_id": drill_state.current_start_id,
                        "window_completed": False,
                        "advanced_to_next_window": False,
                    },
                }
            )

        stats = repository.read_stats()
        block_items = block_selection_service.build_block(
            config=block_config,
            items=items,
            stats_by_id=stats,
        )
        return jsonify(
            {
                "trainer_id": TRAINER_ID,
                "mode": block_config.mode,
                "problem_mode": block_config.problem_mode,
                "block_size": block_config.block_size,
                "total_items": len(block_items),
                "items": [
                    {
                        "id": item.id,
                        "base": item.base,
                        "translation": item.translation,
                        "preposition_options": _build_preposition_options(
                            correct_preposition=item.preposition,
                            all_choices=list(trainer_config.choices),
                        ),
                    }
                    for item in block_items
                ],
            }
        )

    @app.post("/api/trainers/<trainer_id>/check")
    def check_answer(trainer_id: str) -> Any:
        if trainer_id != TRAINER_ID:
            return _json_error("Trainer not found", 404, details=trainer_id)

        body = request.get_json(silent=True) or {}
        item_id = body.get("item_id")
        selected_preposition = body.get("preposition")
        selected_case = body.get("case")
        mode = body.get("mode", "random")
        check_case = body.get("check_case", True)
        if not isinstance(check_case, bool):
            return _json_error("Invalid request", 400, details="check_case must be boolean")
        if not item_id or not selected_preposition:
            return _json_error(
                "Invalid request",
                400,
                details="item_id and preposition are required",
            )
        if mode == "drill" and not check_case:
            return _json_error("Validation error", 400, details="check_case=false is not allowed in drill mode")
        if check_case and not selected_case:
            return _json_error("Invalid request", 400, details="case is required when check_case is true")

        _, items = repository.read_items()
        item_by_id = {item.id: item for item in items}
        target_item = item_by_id.get(item_id)
        if not target_item:
            return _json_error("Item not found", 404, details=item_id)

        result = answer_check_service.check_and_persist(
            item=target_item,
            selected_preposition=selected_preposition,
            selected_case=selected_case,
            repository=repository,
            check_case=check_case,
            mode=mode,
        )

        payload: Dict[str, Any] = {
            "trainer_id": TRAINER_ID,
            "item_id": result.item_id,
            "case_checked": result.case_checked,
            "preposition_correct": result.preposition_correct,
            "case_correct": result.case_correct,
            "full_correct": result.full_correct,
            "correct_answer": {
                "preposition": result.correct_preposition,
                "case": result.correct_case,
            },
            "correct_phrase": target_item.phrase,
            "example_de": target_item.example_de,
            "example_ru": target_item.example_ru,
        }

        if mode == "drill":
            if not active_drill_run:
                drill_state = repository.read_drill_state()
                drill_items = drill_service.build_window(items=items, state=drill_state)
                active_drill_run.update(
                    {
                        "window_ids": [item.id for item in drill_items],
                        "results": [],
                        "next_index": 0,
                        "current_start_id": drill_state.current_start_id,
                        "window_size": DRILL_WINDOW_SIZE,
                    }
                )

            window_ids = list(active_drill_run.get("window_ids", []))
            run_results = list(active_drill_run.get("results", []))
            next_index = int(active_drill_run.get("next_index", 0))
            if window_ids and next_index < len(window_ids):
                expected_item_id = window_ids[next_index]
                if item_id == expected_item_id:
                    run_results.append(result)
                    next_index += 1
                else:
                    # Unknown/outdated item_id for current window: keep progress unchanged.
                    pass

            active_drill_run["results"] = run_results
            active_drill_run["next_index"] = next_index

            window_completed = next_index == len(window_ids) == DRILL_WINDOW_SIZE
            advanced_to_next_window = False

            if window_completed:
                before_state = repository.read_drill_state()
                after_state = drill_service.finalize_run(
                    items=items,
                    results=run_results,
                    repository=repository,
                )
                advanced_to_next_window = after_state.current_start_id != before_state.current_start_id
                next_window_items = drill_service.build_window(items=items, state=after_state)
                active_drill_run.update(
                    {
                        "window_ids": [item.id for item in next_window_items],
                        "results": [],
                        "next_index": 0,
                        "current_start_id": after_state.current_start_id,
                        "window_size": DRILL_WINDOW_SIZE,
                    }
                )
                current_start_id = after_state.current_start_id
            else:
                current_start_id = active_drill_run.get("current_start_id")

            payload["drill"] = {
                "window_size": DRILL_WINDOW_SIZE,
                "current_start_id": current_start_id,
                "window_completed": window_completed,
                "advanced_to_next_window": advanced_to_next_window,
            }

        return jsonify(payload)

    @app.errorhandler(ValidationError)
    def handle_validation_error(exc: ValidationError) -> Any:
        return _json_error("Invalid trainer data", 500, details=str(exc))

    return app
