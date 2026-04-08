"""Models for session/block configuration."""

from dataclasses import dataclass

SUPPORTED_MODES = {"random", "test", "drill"}
LEGACY_MODE_ALIASES = {"learn": "random"}


@dataclass(frozen=True)
class SessionBlockConfig:
    """Runtime block configuration selected by a user."""

    mode: str
    problem_mode: bool
    block_size: int

    def __post_init__(self) -> None:
        canonical_mode = LEGACY_MODE_ALIASES.get(self.mode, self.mode)
        object.__setattr__(self, "mode", canonical_mode)
        if self.mode not in SUPPORTED_MODES:
            raise ValueError("SessionBlockConfig.mode must be 'random', 'test' or 'drill'")
        if self.block_size <= 0:
            raise ValueError("SessionBlockConfig.block_size must be positive")
