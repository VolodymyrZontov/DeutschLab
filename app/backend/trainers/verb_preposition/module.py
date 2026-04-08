"""Module metadata for trainer extension points."""

TRAINER_ID = "verb_preposition"


class VerbPrepositionModule:
    """Wires components for the verb_preposition trainer.

    Parser and repository implementations are intentionally deferred to task_002.
    """

    trainer_id = TRAINER_ID

