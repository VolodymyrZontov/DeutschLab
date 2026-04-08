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

    def test_create_block_returns_items_for_frontend(self) -> None:
        tmp, _data_dir, app = self._create_app_with_data()
        try:
            with app.test_client() as client:
                response = client.post(
                    "/api/trainers/verb_preposition/blocks",
                    json={"mode": "learn", "problem_mode": False, "block_size": 2},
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
                    json={"mode": "learn", "block_size": "two"},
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
                json={"mode": "learn", "block_size": 1},
            )
            check_response = client.post(
                "/api/trainers/unknown/check",
                json={"item_id": "vp_001", "preposition": "bei", "case": "Dat"},
            )
            self.assertEqual(block_response.status_code, 404)
            self.assertEqual(check_response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
