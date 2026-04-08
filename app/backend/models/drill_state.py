"""Model for persisted drill progress state."""

from dataclasses import dataclass


@dataclass(frozen=True)
class DrillState:
    """Persisted drill state for a trainer."""

    window_size: int
    current_start_id: str

    def __post_init__(self) -> None:
        if self.window_size <= 0:
            raise ValueError("DrillState.window_size must be positive")
        if not self.current_start_id.strip():
            raise ValueError("DrillState.current_start_id must be non-empty")
