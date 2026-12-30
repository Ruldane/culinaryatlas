"""How a service says that it is only busy, so that the same work is worth another try."""


class TryLaterError(Exception):
    """Another service cannot answer now. All the work of this kind waits before it asks again."""

    def __init__(self, message: str, *, seconds: int = 60) -> None:
        super().__init__(message)
        self.seconds = seconds
