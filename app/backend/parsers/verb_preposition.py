"""Parsers for the verb_preposition trainer file formats."""

from datetime import datetime
from typing import Optional

from app.backend.models import DrillState, ItemStats, TrainerConfig, TrainerItem
from app.backend.parsers.base import TrainerDataParser, TrainerStatsParser
from app.backend.parsers.errors import ValidationError

TRAINER_ID = "verb_preposition"
_OPTION_KEYS = {"trainer", "choices", "version"}
_ITEM_KEYS = {
    "id",
    "phrase",
    "base",
    "preposition",
    "case",
    "translation",
    "example_de",
    "example_ru",
}
_STATS_KEYS = {"shown", "prep_correct", "case_correct", "full_correct", "wrong", "last_seen"}
_DRILL_KEYS = {"window_size", "current_start_id"}


def _normalize_lines(raw_text: str) -> list[str]:
    return [line.strip() for line in raw_text.splitlines() if line.strip()]


def _parse_sections(raw_text: str, allowed: set[str]) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {}
    current_section: Optional[str] = None

    for lineno, raw_line in enumerate(raw_text.splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue

        if line.startswith("[") and line.endswith("]"):
            current_section = line[1:-1].strip()
            if current_section not in allowed:
                raise ValidationError(f"Line {lineno}: unknown section [{current_section}]")
            if current_section in sections:
                raise ValidationError(f"Line {lineno}: duplicate section [{current_section}]")
            sections[current_section] = []
            continue

        if current_section is None:
            raise ValidationError(f"Line {lineno}: content outside of section")

        sections[current_section].append(line)

    return sections


def _parse_key_value(token: str, lineno: int, *, allow_empty_value: bool = False) -> tuple[str, str]:
    if "=" not in token:
        raise ValidationError(f"Line {lineno}: expected key=value pair, got '{token}'")
    key, value = token.split("=", 1)
    key = key.strip()
    value = value.strip()
    if not key:
        raise ValidationError(f"Line {lineno}: empty key in '{token}'")
    if not value and not allow_empty_value:
        raise ValidationError(f"Line {lineno}: empty value for key '{key}'")
    return key, value


class VerbPrepositionDataParser(TrainerDataParser):
    """Parses data/verb_preposition/data.txt."""

    def parse(self, raw_text: str) -> tuple[TrainerConfig, list[TrainerItem]]:
        sections = _parse_sections(raw_text, allowed={"OPTIONS", "ITEMS"})
        if "OPTIONS" not in sections:
            raise ValidationError("Missing required section [OPTIONS]")
        if "ITEMS" not in sections:
            raise ValidationError("Missing required section [ITEMS]")
        if not sections["ITEMS"]:
            raise ValidationError("Section [ITEMS] must contain at least one item")

        options = self._parse_options(sections["OPTIONS"])
        items = self._parse_items(sections["ITEMS"], choices=set(options.choices))

        return options, items

    def _parse_options(self, lines: list[str]) -> TrainerConfig:
        if not lines:
            raise ValidationError("Section [OPTIONS] must not be empty")

        values: dict[str, str] = {}
        for lineno, line in enumerate(lines, start=1):
            key, value = _parse_key_value(line, lineno)
            if key not in _OPTION_KEYS:
                raise ValidationError(f"[OPTIONS] line {lineno}: unsupported key '{key}'")
            if key in values:
                raise ValidationError(f"[OPTIONS] line {lineno}: duplicate key '{key}'")
            values[key] = value

        missing = sorted(_OPTION_KEYS - values.keys())
        if missing:
            raise ValidationError(f"[OPTIONS] missing keys: {', '.join(missing)}")

        trainer = values["trainer"]
        if trainer != TRAINER_ID:
            raise ValidationError(f"[OPTIONS] trainer must be '{TRAINER_ID}'")

        choices = tuple(choice.strip() for choice in values["choices"].split(","))
        if any(not choice for choice in choices):
            raise ValidationError("[OPTIONS] choices must not contain empty entries")
        if len(set(choices)) != len(choices):
            raise ValidationError("[OPTIONS] choices must not contain duplicates")

        try:
            version = int(values["version"])
        except ValueError as exc:
            raise ValidationError("[OPTIONS] version must be integer") from exc

        return TrainerConfig(trainer=trainer, choices=choices, version=version)

    def _parse_items(self, lines: list[str], choices: set[str]) -> list[TrainerItem]:
        items: list[TrainerItem] = []
        seen_ids: set[str] = set()

        for lineno, line in enumerate(lines, start=1):
            parts = [part.strip() for part in line.split("|")]
            if not parts:
                raise ValidationError(f"[ITEMS] line {lineno}: empty entry")

            values: dict[str, str] = {}
            for part in parts:
                key, value = _parse_key_value(part, lineno)
                if key not in _ITEM_KEYS:
                    raise ValidationError(f"[ITEMS] line {lineno}: unsupported key '{key}'")
                if key in values:
                    raise ValidationError(f"[ITEMS] line {lineno}: duplicate key '{key}'")
                values[key] = value

            missing = sorted(_ITEM_KEYS - values.keys())
            if missing:
                raise ValidationError(f"[ITEMS] line {lineno}: missing keys: {', '.join(missing)}")

            item_id = values["id"]
            if item_id in seen_ids:
                raise ValidationError(f"[ITEMS] line {lineno}: duplicate item id '{item_id}'")
            seen_ids.add(item_id)

            preposition = values["preposition"]
            if preposition not in choices:
                raise ValidationError(
                    f"[ITEMS] line {lineno}: preposition '{preposition}' is not in choices"
                )

            try:
                item = TrainerItem(
                    id=item_id,
                    phrase=values["phrase"],
                    base=values["base"],
                    preposition=preposition,
                    case=values["case"],
                    translation=values["translation"],
                    example_de=values["example_de"],
                    example_ru=values["example_ru"],
                )
            except ValueError as exc:
                raise ValidationError(f"[ITEMS] line {lineno}: {exc}") from exc

            items.append(item)

        return items


class VerbPrepositionStatsParser(TrainerStatsParser):
    """Parses data/verb_preposition/stats.txt."""

    def parse(self, raw_text: str) -> dict[str, ItemStats]:
        if not _normalize_lines(raw_text):
            return {}

        sections = _parse_sections(raw_text, allowed={"STATS"})
        if "STATS" not in sections:
            raise ValidationError("Missing required section [STATS]")

        result: dict[str, ItemStats] = {}
        for lineno, line in enumerate(sections["STATS"], start=1):
            parts = [part.strip() for part in line.split("|")]
            if len(parts) < 2:
                raise ValidationError(f"[STATS] line {lineno}: invalid entry format")

            item_id = parts[0]
            if not item_id:
                raise ValidationError(f"[STATS] line {lineno}: empty item id")
            if item_id in result:
                raise ValidationError(f"[STATS] line {lineno}: duplicate item id '{item_id}'")

            values: dict[str, str] = {}
            for token in parts[1:]:
                key, value = _parse_key_value(token, lineno, allow_empty_value=True)
                if key not in _STATS_KEYS:
                    raise ValidationError(f"[STATS] line {lineno}: unsupported key '{key}'")
                if key in values:
                    raise ValidationError(f"[STATS] line {lineno}: duplicate key '{key}'")
                values[key] = value

            missing = sorted(_STATS_KEYS - values.keys())
            if missing:
                raise ValidationError(f"[STATS] line {lineno}: missing keys: {', '.join(missing)}")

            try:
                shown = int(values["shown"])
                prep_correct = int(values["prep_correct"])
                case_correct = int(values["case_correct"])
                full_correct = int(values["full_correct"])
                wrong = int(values["wrong"])
            except ValueError as exc:
                raise ValidationError(f"[STATS] line {lineno}: counters must be integers") from exc

            last_seen_raw = values["last_seen"]
            last_seen = None
            if last_seen_raw:
                try:
                    last_seen = datetime.fromisoformat(last_seen_raw)
                except ValueError as exc:
                    raise ValidationError(
                        f"[STATS] line {lineno}: invalid last_seen timestamp"
                    ) from exc

            try:
                result[item_id] = ItemStats(
                    item_id=item_id,
                    shown=shown,
                    prep_correct=prep_correct,
                    case_correct=case_correct,
                    full_correct=full_correct,
                    wrong=wrong,
                    last_seen=last_seen,
                )
            except ValueError as exc:
                raise ValidationError(f"[STATS] line {lineno}: {exc}") from exc

        return result


class VerbPrepositionDrillStateParser:
    """Parses data/verb_preposition/drill_state.txt."""

    def parse(self, raw_text: str) -> DrillState:
        sections = _parse_sections(raw_text, allowed={"DRILL"})
        if "DRILL" not in sections:
            raise ValidationError("Missing required section [DRILL]")
        lines = sections["DRILL"]
        if not lines:
            raise ValidationError("Section [DRILL] must not be empty")

        values: dict[str, str] = {}
        for lineno, line in enumerate(lines, start=1):
            key, value = _parse_key_value(line, lineno)
            if key not in _DRILL_KEYS:
                raise ValidationError(f"[DRILL] line {lineno}: unsupported key '{key}'")
            if key in values:
                raise ValidationError(f"[DRILL] line {lineno}: duplicate key '{key}'")
            values[key] = value

        missing = sorted(_DRILL_KEYS - values.keys())
        if missing:
            raise ValidationError(f"[DRILL] missing keys: {', '.join(missing)}")

        try:
            window_size = int(values["window_size"])
        except ValueError as exc:
            raise ValidationError("[DRILL] window_size must be integer") from exc

        try:
            return DrillState(window_size=window_size, current_start_id=values["current_start_id"])
        except ValueError as exc:
            raise ValidationError(f"[DRILL] {exc}") from exc
