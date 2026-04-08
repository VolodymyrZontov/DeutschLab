"""Integration tests for HTTP API contracts."""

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


class ApiIntegrationTests(unittest.TestCase):
    def _build_app_with_data(self):
        tmp = TemporaryDirectory()
        data_dir = Path(tmp.name) / "data" / "verb_preposition"
        data_dir.mkdir(parents=True, exist_ok=True)
        (data_dir / "data.txt").write_text(DATA_FIXTURE, encoding="utf-8")
        app = create_app(data_dir=str(data_dir))
        app.testing = True
        return tmp, app

    def test_full_frontend_flow_for_block_and_check(self) -> None:
        tmp, app = self._build_app_with_data()
        try:
            with app.test_client() as client:
                trainers = client.get("/api/trainers")
                self.assertEqual(trainers.status_code, 200)
                trainers_payload = trainers.get_json()
                self.assertEqual(trainers_payload["trainers"][0]["id"], "verb_preposition")

                config = client.get("/api/trainers/verb_preposition/config")
                self.assertEqual(config.status_code, 200)
                config_payload = config.get_json()
                self.assertIn("choices", config_payload["config"])
                self.assertIn("modes", config_payload["config"])

                block = client.post(
                    "/api/trainers/verb_preposition/blocks",
                    json={"mode": "learn", "problem_mode": False, "block_size": 2},
                )
                self.assertEqual(block.status_code, 200)
                block_payload = block.get_json()
                self.assertEqual(block_payload["total_items"], 2)
                first_item_id = block_payload["items"][0]["id"]

                check = client.post(
                    "/api/trainers/verb_preposition/check",
                    json={"item_id": first_item_id, "preposition": "bei", "case": "Dat"},
                )
                self.assertEqual(check.status_code, 200)
                check_payload = check.get_json()
                self.assertIn("preposition_correct", check_payload)
                self.assertIn("case_correct", check_payload)
                self.assertIn("full_correct", check_payload)
                self.assertIn("correct_answer", check_payload)
                self.assertIn("example_de", check_payload)
                self.assertIn("example_ru", check_payload)
        finally:
            tmp.cleanup()

    def test_validation_and_not_found_errors(self) -> None:
        tmp, app = self._build_app_with_data()
        try:
            with app.test_client() as client:
                invalid_block = client.post(
                    "/api/trainers/verb_preposition/blocks",
                    json={"mode": "learn", "block_size": "invalid"},
                )
                self.assertEqual(invalid_block.status_code, 400)
                self.assertEqual(invalid_block.get_json()["error"], "Invalid request")

                unknown_trainer = client.post(
                    "/api/trainers/unknown/check",
                    json={"item_id": "vp_001", "preposition": "bei", "case": "Dat"},
                )
                self.assertEqual(unknown_trainer.status_code, 404)
                self.assertEqual(unknown_trainer.get_json()["error"], "Trainer not found")

                missing_item = client.post(
                    "/api/trainers/verb_preposition/check",
                    json={"item_id": "vp_999", "preposition": "bei", "case": "Dat"},
                )
                self.assertEqual(missing_item.status_code, 404)
                self.assertEqual(missing_item.get_json()["error"], "Item not found")
        finally:
            tmp.cleanup()


if __name__ == "__main__":
    unittest.main()
