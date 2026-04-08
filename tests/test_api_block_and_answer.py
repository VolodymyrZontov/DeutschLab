"""API tests for block launch and answer check endpoints."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from app.backend.api import create_app


DATA_FIXTURE = """[OPTIONS]
trainer=verb_preposition
choices=an,auf,bei,mit,ueber
version=1

[ITEMS]
id=vp_001 | phrase=sich beschweren bei + Dat. | base=sich beschweren | preposition=bei | case=Dat | translation=жаловаться кому-то | example_de=Ich beschwere mich bei dem Chef. | example_ru=Я жалуюсь шефу.
id=vp_002 | phrase=warten auf + Akk. | base=warten | preposition=auf | case=Akk | translation=ждать кого-то | example_de=Ich warte auf den Bus. | example_ru=Я жду автобус.
id=vp_003 | phrase=rechnen mit + Dat. | base=rechnen | preposition=mit | case=Dat | translation=рассчитывать на что-то | example_de=Wir rechnen mit dir. | example_ru=Мы рассчитываем на тебя.
id=vp_004 | phrase=denken an + Akk. | base=denken | preposition=an | case=Akk | translation=думать о чем-то | example_de=Ich denke an dich. | example_ru=Я думаю о тебе.
id=vp_005 | phrase=sprechen ueber + Akk. | base=sprechen | preposition=ueber | case=Akk | translation=говорить о чем-то | example_de=Wir sprechen ueber das Thema. | example_ru=Мы говорим об этой теме.
id=vp_006 | phrase=arbeiten bei + Dat. | base=arbeiten | preposition=bei | case=Dat | translation=работать где-то | example_de=Er arbeitet bei einer Firma. | example_ru=Он работает в компании.
"""

SMALL_DATA_FIXTURE = """[OPTIONS]
trainer=verb_preposition
choices=an,auf,bei,mit,ueber
version=1

[ITEMS]
id=vp_001 | phrase=sich beschweren bei + Dat. | base=sich beschweren | preposition=bei | case=Dat | translation=жаловаться кому-то | example_de=Ich beschwere mich bei dem Chef. | example_ru=Я жалуюсь шефу.
id=vp_002 | phrase=warten auf + Akk. | base=warten | preposition=auf | case=Akk | translation=ждать кого-то | example_de=Ich warte auf den Bus. | example_ru=Я жду автобус.
id=vp_003 | phrase=rechnen mit + Dat. | base=rechnen | preposition=mit | case=Dat | translation=рассчитывать на что-то | example_de=Wir rechnen mit dir. | example_ru=Мы рассчитываем на тебя.
"""


class BlockAndAnswerApiTests(unittest.TestCase):
    def _create_app_with_data(self):
        tmp = TemporaryDirectory()
        data_dir = Path(tmp.name) / "data" / "verb_preposition"
        data_dir.mkdir(parents=True, exist_ok=True)
        (data_dir / "data.txt").write_text(DATA_FIXTURE, encoding="utf-8")
        app = create_app(data_dir=str(data_dir))
        app.testing = True
        return tmp, data_dir, app

    def _create_app_with_small_data(self):
        tmp = TemporaryDirectory()
        data_dir = Path(tmp.name) / "data" / "verb_preposition"
        data_dir.mkdir(parents=True, exist_ok=True)
        (data_dir / "data.txt").write_text(SMALL_DATA_FIXTURE, encoding="utf-8")
        app = create_app(data_dir=str(data_dir))
        app.testing = True
        return tmp, data_dir, app

    def test_create_block_returns_items_for_frontend(self) -> None:
        tmp, _data_dir, app = self._create_app_with_data()
        try:
            with app.test_client() as client:
                response = client.post(
                    "/api/trainers/verb_preposition/blocks",
                    json={"mode": "random", "problem_mode": False, "block_size": 2},
                )
                self.assertEqual(response.status_code, 200)
                payload = response.get_json()
                self.assertEqual(payload["trainer_id"], "verb_preposition")
                self.assertEqual(payload["total_items"], 2)
                self.assertEqual(len(payload["items"]), 2)
                self.assertIn("base", payload["items"][0])
                self.assertIn("preposition_options", payload["items"][0])
                self.assertEqual(len(payload["items"][0]["preposition_options"]), 3)
                self.assertEqual(
                    len(set(payload["items"][0]["preposition_options"])),
                    3,
                )
        finally:
            tmp.cleanup()

    def test_create_block_returns_400_on_invalid_payload(self) -> None:
        tmp, _data_dir, app = self._create_app_with_data()
        try:
            with app.test_client() as client:
                response = client.post(
                    "/api/trainers/verb_preposition/blocks",
                    json={"mode": "random", "block_size": "two"},
                )
                self.assertEqual(response.status_code, 400)
                payload = response.get_json()
                self.assertEqual(payload["error"], "Invalid request")
        finally:
            tmp.cleanup()

    def test_check_answer_returns_result_and_persists_stats(self) -> None:
        tmp, data_dir, app = self._create_app_with_data()
        try:
            with app.test_client() as client:
                response = client.post(
                    "/api/trainers/verb_preposition/check",
                    json={"item_id": "vp_001", "preposition": "bei", "case": "Akk"},
                )
                self.assertEqual(response.status_code, 200)
                payload = response.get_json()
                self.assertTrue(payload["case_checked"])
                self.assertTrue(payload["preposition_correct"])
                self.assertFalse(payload["case_correct"])
                self.assertFalse(payload["full_correct"])
                self.assertEqual(payload["correct_answer"]["case"], "Dat")
                self.assertIn("correct_phrase", payload)
                self.assertIn("Dat.", payload["correct_phrase"])
                self.assertEqual(payload["example_de"], "Ich beschwere mich bei dem Chef.")
                self.assertEqual(payload["example_ru"], "Я жалуюсь шефу.")

            stats_path = data_dir / "stats.txt"
            self.assertTrue(stats_path.exists())
            content = stats_path.read_text(encoding="utf-8")
            self.assertIn("vp_001", content)
            self.assertIn("shown=1", content)
            self.assertIn("wrong=1", content)
        finally:
            tmp.cleanup()

    def test_check_answer_case_toggle_disabled(self) -> None:
        tmp, data_dir, app = self._create_app_with_data()
        try:
            with app.test_client() as client:
                response = client.post(
                    "/api/trainers/verb_preposition/check",
                    json={"item_id": "vp_001", "preposition": "bei", "check_case": False},
                )
                self.assertEqual(response.status_code, 200)
                payload = response.get_json()
                self.assertFalse(payload["case_checked"])
                self.assertIsNone(payload["case_correct"])
                self.assertTrue(payload["full_correct"])
                self.assertIn("correct_phrase", payload)
                self.assertEqual(payload["example_de"], "Ich beschwere mich bei dem Chef.")
                self.assertEqual(payload["example_ru"], "Я жалуюсь шефу.")

            content = (data_dir / "stats.txt").read_text(encoding="utf-8")
            self.assertIn("prep_correct=1", content)
            self.assertIn("case_correct=0", content)
            self.assertIn("full_correct=1", content)
            self.assertIn("wrong=0", content)
        finally:
            tmp.cleanup()

    def test_check_answer_returns_404_for_missing_item(self) -> None:
        tmp, _data_dir, app = self._create_app_with_data()
        try:
            with app.test_client() as client:
                response = client.post(
                    "/api/trainers/verb_preposition/check",
                    json={"item_id": "vp_999", "preposition": "bei", "case": "Dat"},
                )
                self.assertEqual(response.status_code, 404)
                payload = response.get_json()
                self.assertEqual(payload["error"], "Item not found")
        finally:
            tmp.cleanup()

    def test_unknown_trainer_endpoints_return_404(self) -> None:
        app = create_app()
        app.testing = True

        with app.test_client() as client:
            block_response = client.post(
                "/api/trainers/unknown/blocks",
                json={"mode": "random", "block_size": 1},
            )
            check_response = client.post(
                "/api/trainers/unknown/check",
                json={"item_id": "vp_001", "preposition": "bei", "case": "Dat"},
            )
            self.assertEqual(block_response.status_code, 404)
            self.assertEqual(check_response.status_code, 404)

    def test_create_block_accepts_legacy_learn_mode_alias(self) -> None:
        tmp, _data_dir, app = self._create_app_with_data()
        try:
            with app.test_client() as client:
                response = client.post(
                    "/api/trainers/verb_preposition/blocks",
                    json={"mode": "learn", "problem_mode": False, "block_size": 1},
                )
                self.assertEqual(response.status_code, 200)
                payload = response.get_json()
                self.assertEqual(payload["mode"], "random")
        finally:
            tmp.cleanup()

    def test_create_block_supports_drill_mode_with_fixed_window(self) -> None:
        tmp, _data_dir, app = self._create_app_with_data()
        try:
            with app.test_client() as client:
                response = client.post(
                    "/api/trainers/verb_preposition/blocks",
                    json={"mode": "drill", "problem_mode": False, "block_size": 99},
                )
                self.assertEqual(response.status_code, 200)
                payload = response.get_json()
                self.assertEqual(payload["mode"], "drill")
                self.assertEqual(payload["block_size"], 5)
                self.assertEqual(payload["total_items"], 5)
                self.assertIn("drill", payload)
                self.assertEqual(payload["drill"]["window_size"], 5)
                self.assertEqual(payload["drill"]["current_start_id"], "vp_001")
        finally:
            tmp.cleanup()

    def test_check_answer_rejects_disabled_case_check_in_drill_mode(self) -> None:
        tmp, _data_dir, app = self._create_app_with_data()
        try:
            with app.test_client() as client:
                response = client.post(
                    "/api/trainers/verb_preposition/check",
                    json={"mode": "drill", "item_id": "vp_001", "preposition": "bei", "check_case": False},
                )
                self.assertEqual(response.status_code, 400)
                payload = response.get_json()
                self.assertEqual(payload["error"], "Validation error")
        finally:
            tmp.cleanup()

    def test_drill_check_reports_window_progress_and_advancement(self) -> None:
        tmp, data_dir, app = self._create_app_with_data()
        try:
            with app.test_client() as client:
                block_response = client.post(
                    "/api/trainers/verb_preposition/blocks",
                    json={"mode": "drill"},
                )
                self.assertEqual(block_response.status_code, 200)
                block_payload = block_response.get_json()
                self.assertEqual(block_payload["mode"], "drill")
                window_ids = [item["id"] for item in block_payload["items"]]
                self.assertEqual(len(window_ids), 5)

                answers = {
                    "vp_001": ("bei", "Dat"),
                    "vp_002": ("auf", "Akk"),
                    "vp_003": ("mit", "Dat"),
                    "vp_004": ("an", "Akk"),
                    "vp_005": ("ueber", "Akk"),
                    "vp_006": ("bei", "Dat"),
                }

                for index, item_id in enumerate(window_ids):
                    preposition, item_case = answers[item_id]
                    response = client.post(
                        "/api/trainers/verb_preposition/check",
                        json={
                            "mode": "drill",
                            "item_id": item_id,
                            "preposition": preposition,
                            "case": item_case,
                            "check_case": True,
                        },
                    )
                    self.assertEqual(response.status_code, 200)
                    payload = response.get_json()
                    self.assertIn("drill", payload)
                    if index < 4:
                        self.assertFalse(payload["drill"]["window_completed"])
                        self.assertFalse(payload["drill"]["advanced_to_next_window"])
                    else:
                        self.assertTrue(payload["drill"]["window_completed"])
                        self.assertTrue(payload["drill"]["advanced_to_next_window"])
                        self.assertEqual(payload["drill"]["current_start_id"], "vp_006")

                drill_state_content = (data_dir / "drill_state.txt").read_text(encoding="utf-8")
                self.assertIn("current_start_id=vp_006", drill_state_content)
        finally:
            tmp.cleanup()

    def test_drill_transport_handles_repeated_item_ids_in_window(self) -> None:
        tmp, data_dir, app = self._create_app_with_small_data()
        try:
            with app.test_client() as client:
                block_response = client.post(
                    "/api/trainers/verb_preposition/blocks",
                    json={"mode": "drill"},
                )
                self.assertEqual(block_response.status_code, 200)
                block_payload = block_response.get_json()
                window_ids = [item["id"] for item in block_payload["items"]]
                self.assertEqual(window_ids, ["vp_001", "vp_002", "vp_003", "vp_001", "vp_002"])

                answers = {
                    "vp_001": ("bei", "Dat"),
                    "vp_002": ("auf", "Akk"),
                    "vp_003": ("mit", "Dat"),
                }

                for index, item_id in enumerate(window_ids):
                    preposition, item_case = answers[item_id]
                    response = client.post(
                        "/api/trainers/verb_preposition/check",
                        json={
                            "mode": "drill",
                            "item_id": item_id,
                            "preposition": preposition,
                            "case": item_case,
                            "check_case": True,
                        },
                    )
                    self.assertEqual(response.status_code, 200)
                    payload = response.get_json()
                    self.assertIn("drill", payload)
                    if index < 4:
                        self.assertFalse(payload["drill"]["window_completed"])
                    else:
                        self.assertTrue(payload["drill"]["window_completed"])
                        self.assertTrue(payload["drill"]["advanced_to_next_window"])
                        # start vp_001 + 5 with len=3 => vp_003
                        self.assertEqual(payload["drill"]["current_start_id"], "vp_003")

                drill_state_content = (data_dir / "drill_state.txt").read_text(encoding="utf-8")
                self.assertIn("current_start_id=vp_003", drill_state_content)
        finally:
            tmp.cleanup()


if __name__ == "__main__":
    unittest.main()
