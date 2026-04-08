"""API tests for trainers list and verb_preposition config endpoints."""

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
"""


class TrainersConfigApiTests(unittest.TestCase):
    def test_get_trainers_returns_supported_tabs(self) -> None:
        app = create_app()
        app.testing = True

        with app.test_client() as client:
            response = client.get("/api/trainers")
            self.assertEqual(response.status_code, 200)
            payload = response.get_json()
            self.assertIn("trainers", payload)
            self.assertEqual(payload["trainers"][0]["id"], "verb_preposition")

    def test_get_verb_preposition_config_returns_ui_contract(self) -> None:
        with TemporaryDirectory() as tmp:
            data_dir = Path(tmp) / "data" / "verb_preposition"
            data_dir.mkdir(parents=True, exist_ok=True)
            (data_dir / "data.txt").write_text(DATA_FIXTURE, encoding="utf-8")

            app = create_app(data_dir=str(data_dir))
            app.testing = True

            with app.test_client() as client:
                response = client.get("/api/trainers/verb_preposition/config")
                self.assertEqual(response.status_code, 200)
                payload = response.get_json()
                self.assertEqual(payload["trainer"]["id"], "verb_preposition")
                self.assertEqual(payload["config"]["choices"], ["an", "auf", "bei", "mit", "ueber"])
                self.assertEqual(payload["config"]["cases"], ["Dat", "Akk"])
                self.assertEqual(payload["config"]["modes"], ["random", "test", "drill"])
                self.assertTrue(payload["config"]["supports_problem_mode"])

    def test_get_unknown_trainer_config_returns_404(self) -> None:
        app = create_app()
        app.testing = True

        with app.test_client() as client:
            response = client.get("/api/trainers/unknown/config")
            self.assertEqual(response.status_code, 404)
            payload = response.get_json()
            self.assertEqual(payload["error"], "Trainer not found")


if __name__ == "__main__":
    unittest.main()
