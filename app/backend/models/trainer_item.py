"""Models for trainer content items."""

from dataclasses import dataclass

SUPPORTED_CASES = {"Dat", "Akk"}


@dataclass(frozen=True)
class TrainerItem:
    """Single exercise item from data.txt."""

    id: str
    phrase: str
    base: str
    preposition: str
    case: str
    translation: str
    example_de: str
    example_ru: str

    def __post_init__(self) -> None:
        if not self.id.strip():
            raise ValueError("TrainerItem.id must be non-empty")
        if not self.phrase.strip():
            raise ValueError("TrainerItem.phrase must be non-empty")
        if not self.base.strip():
            raise ValueError("TrainerItem.base must be non-empty")
        if not self.preposition.strip():
            raise ValueError("TrainerItem.preposition must be non-empty")
        if self.case not in SUPPORTED_CASES:
            raise ValueError("TrainerItem.case must be 'Dat' or 'Akk'")
        if not self.translation.strip():
            raise ValueError("TrainerItem.translation must be non-empty")
        if not self.example_de.strip():
            raise ValueError("TrainerItem.example_de must be non-empty")
        if not self.example_ru.strip():
            raise ValueError("TrainerItem.example_ru must be non-empty")
