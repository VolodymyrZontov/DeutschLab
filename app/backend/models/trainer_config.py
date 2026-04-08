"""Models for trainer-level configuration."""

from dataclasses import dataclass


@dataclass(frozen=True)
class TrainerConfig:
    """Trainer options loaded from [OPTIONS] section."""

    trainer: str
    choices: tuple[str, ...]
    version: int

    def __post_init__(self) -> None:
        if not self.trainer.strip():
            raise ValueError("TrainerConfig.trainer must be non-empty")
        if not self.choices:
            raise ValueError("TrainerConfig.choices must contain at least one value")
        for choice in self.choices:
            if not choice.strip():
                raise ValueError("TrainerConfig.choices cannot contain empty values")
        if self.version <= 0:
            raise ValueError("TrainerConfig.version must be positive")
