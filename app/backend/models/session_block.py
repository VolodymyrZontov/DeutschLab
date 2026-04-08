"""Models for session/block configuration."""

from dataclasses import dataclass

SUPPORTED_MODES = {"learn", "test"}


@dataclass(frozen=True)
class SessionBlockConfig:
    """Runtime block configuration selected by a user."""

    mode: str
    problem_mode: bool
    block_size: int

    def __post_init__(self) -> None:
        if self.mode not in SUPPORTED_MODES:
            raise ValueError("SessionBlockConfig.mode must be 'learn' or 'test'")
        if self.block_size <= 0:
            raise ValueError("SessionBlockConfig.block_size must be positive")
