"""Unit tests for verb_preposition file repository."""

import unittest
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from app.backend.models import ItemStats
from app.backend.repositories import VerbPrepositionFileRepository


DATA_FIXTURE = """[OPTIONS]
trainer=verb_preposition
choices=an,auf,bei,mit,ueber
version=1

[ITEMS]
id=vp_001 | phrase=sich beschweren bei + Dat. | base=sich beschweren | preposition=bei | case=Dat | translation=жаловаться кому-то | example_de=Ich beschwere mich bei dem Chef. | example_ru=Я жалуюсь шефу.
id=vp_002 | phrase=warten auf + Akk. | base=warten | preposition=auf | case=Akk | translation=ждать кого-то | example_de=Ich warte auf den Bus. | example_ru=Я жду автобус.
"""


class VerbPrepositionRepositoryTests(unittest.TestCase):
    def test_read_stats_returns_empty_when_file_missing(self) -> None:
        with TemporaryDirectory() as tmp:
            data_dir = Path(tmp) / "data" / "verb_preposition"
            data_dir.mkdir(parents=True, exist_ok=True)
            (data_dir / "data.txt").write_text(DATA_FIXTURE, encoding="utf-8")

            repo = VerbPrepositionFileRepository(data_dir=data_dir)
            stats = repo.read_stats()

            self.assertEqual(stats, {})

    def test_save_stats_creates_file_and_round_trips(self) -> None:
        with TemporaryDirectory() as tmp:
            data_dir = Path(tmp) / "data" / "verb_preposition"
            data_dir.mkdir(parents=True, exist_ok=True)
            (data_dir / "data.txt").write_text(DATA_FIXTURE, encoding="utf-8")

            repo = VerbPrepositionFileRepository(data_dir=data_dir)
            payload = {
                "vp_002": ItemStats(
                    item_id="vp_002",
                    shown=3,
                    prep_correct=2,
                    case_correct=2,
                    full_correct=2,
                    wrong=1,
                    last_seen=datetime(2026, 4, 8, 11, 30, 0),
                ),
                "vp_001": ItemStats(
                    item_id="vp_001",
                    shown=1,
                    prep_correct=1,
                    case_correct=1,
                    full_correct=1,
                    wrong=0,
                    last_seen=datetime(2026, 4, 8, 11, 29, 0),
                ),
            }

            repo.save_stats(payload)

            stats_path = data_dir / "stats.txt"
            self.assertTrue(stats_path.exists())

            content = stats_path.read_text(encoding="utf-8")
            self.assertTrue(content.startswith("[STATS]\n"))
            lines = content.splitlines()
            self.assertEqual(lines[1].split(" | ")[0], "vp_001")
            self.assertEqual(lines[2].split(" | ")[0], "vp_002")

            loaded = repo.read_stats()
            self.assertEqual(loaded["vp_002"].shown, 3)
            self.assertEqual(loaded["vp_001"].full_correct, 1)

    def test_read_drill_state_returns_default_when_file_missing(self) -> None:
        with TemporaryDirectory() as tmp:
            data_dir = Path(tmp) / "data" / "verb_preposition"
            data_dir.mkdir(parents=True, exist_ok=True)
            (data_dir / "data.txt").write_text(DATA_FIXTURE, encoding="utf-8")

            repo = VerbPrepositionFileRepository(data_dir=data_dir)
            state = repo.read_drill_state()

            self.assertEqual(state.window_size, 5)
            self.assertEqual(state.current_start_id, "vp_001")

    def test_save_drill_state_creates_file_and_round_trips(self) -> None:
        with TemporaryDirectory() as tmp:
            data_dir = Path(tmp) / "data" / "verb_preposition"
            data_dir.mkdir(parents=True, exist_ok=True)
            (data_dir / "data.txt").write_text(DATA_FIXTURE, encoding="utf-8")

            repo = VerbPrepositionFileRepository(data_dir=data_dir)
            default_state = repo.read_drill_state()
            updated_state = default_state.__class__(
                window_size=5,
                current_start_id="vp_002",
            )
            repo.save_drill_state(updated_state)

            drill_path = data_dir / "drill_state.txt"
            self.assertTrue(drill_path.exists())
            self.assertIn("[DRILL]", drill_path.read_text(encoding="utf-8"))

            loaded = repo.read_drill_state()
            self.assertEqual(loaded.window_size, 5)
            self.assertEqual(loaded.current_start_id, "vp_002")


if __name__ == "__main__":
    unittest.main()
