"""Unit tests for verb_preposition parsers."""

import unittest

from app.backend.parsers import ValidationError
from app.backend.parsers.verb_preposition import (
    VerbPrepositionDataParser,
    VerbPrepositionDrillStateParser,
    VerbPrepositionStatsParser,
)


VALID_DATA = """[OPTIONS]
trainer=verb_preposition
choices=an,auf,bei,mit,ueber
version=1

[ITEMS]
id=vp_001 | phrase=sich beschweren bei + Dat. | base=sich beschweren | preposition=bei | case=Dat | translation=жаловаться кому-то | example_de=Ich beschwere mich bei dem Chef. | example_ru=Я жалуюсь шефу.
id=vp_002 | phrase=warten auf + Akk. | base=warten | preposition=auf | case=Akk | translation=ждать кого-то | example_de=Ich warte auf den Bus. | example_ru=Я жду автобус.
"""

VALID_STATS = """[STATS]
vp_001 | shown=12 | prep_correct=10 | case_correct=9 | full_correct=8 | wrong=4 | last_seen=2026-04-07T20:15:00
vp_002 | shown=20 | prep_correct=20 | case_correct=20 | full_correct=20 | wrong=0 | last_seen=2026-04-07T20:18:00
"""

VALID_DRILL_STATE = """[DRILL]
window_size=5
current_start_id=vp_001
"""


class VerbPrepositionDataParserTests(unittest.TestCase):
    def setUp(self) -> None:
        self.parser = VerbPrepositionDataParser()

    def test_parse_valid_data(self) -> None:
        config, items = self.parser.parse(VALID_DATA)

        self.assertEqual(config.trainer, "verb_preposition")
        self.assertEqual(config.version, 1)
        self.assertEqual(config.choices, ("an", "auf", "bei", "mit", "ueber"))
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0].id, "vp_001")
        self.assertEqual(items[1].case, "Akk")
        self.assertEqual(items[0].example_de, "Ich beschwere mich bei dem Chef.")
        self.assertEqual(items[1].example_ru, "Я жду автобус.")

    def test_parse_raises_for_missing_items_section(self) -> None:
        broken = """[OPTIONS]
trainer=verb_preposition
choices=bei
version=1
"""

        with self.assertRaises(ValidationError):
            self.parser.parse(broken)

    def test_parse_raises_for_preposition_not_in_choices(self) -> None:
        broken = """[OPTIONS]
trainer=verb_preposition
choices=bei,mit
version=1

[ITEMS]
id=vp_001 | phrase=warten auf + Akk. | base=warten | preposition=auf | case=Akk | translation=ждать кого-то | example_de=Ich warte auf dich. | example_ru=Я жду тебя.
"""

        with self.assertRaises(ValidationError):
            self.parser.parse(broken)


class VerbPrepositionStatsParserTests(unittest.TestCase):
    def setUp(self) -> None:
        self.parser = VerbPrepositionStatsParser()

    def test_parse_valid_stats(self) -> None:
        stats = self.parser.parse(VALID_STATS)

        self.assertEqual(len(stats), 2)
        self.assertEqual(stats["vp_001"].shown, 12)
        self.assertEqual(stats["vp_002"].wrong, 0)

    def test_parse_raises_for_invalid_timestamp(self) -> None:
        broken = """[STATS]
vp_001 | shown=1 | prep_correct=1 | case_correct=1 | full_correct=1 | wrong=0 | last_seen=bad_timestamp
"""

        with self.assertRaises(ValidationError):
            self.parser.parse(broken)


class VerbPrepositionDrillStateParserTests(unittest.TestCase):
    def setUp(self) -> None:
        self.parser = VerbPrepositionDrillStateParser()

    def test_parse_valid_drill_state(self) -> None:
        state = self.parser.parse(VALID_DRILL_STATE)

        self.assertEqual(state.window_size, 5)
        self.assertEqual(state.current_start_id, "vp_001")

    def test_parse_raises_for_missing_required_key(self) -> None:
        broken = """[DRILL]
window_size=5
"""
        with self.assertRaises(ValidationError):
            self.parser.parse(broken)


if __name__ == "__main__":
    unittest.main()
