"""The voice of a capsule: a private file. Its first bytes say what it is, not its name."""

import secrets
from typing import Any

from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.infrastructure.storage import FileStore
from app.modules.capsules.models import Capsule
from app.modules.outbox.service import Handler, enqueue

DELETE = "capsule.delete_voice"
MAX_BYTES = 5 * 1024 * 1024


def recognize(content: bytes) -> str:
    """Return the type of a recording. The three that the browsers make are accepted."""
    if content.startswith(b"\x1a\x45\xdf\xa3"):
        return "audio/webm"
    if content.startswith(b"OggS"):
        return "audio/ogg"
    if content[4:8] == b"ftyp":
        return "audio/mp4"
    raise ApiError(422, "not_a_voice", "This file is not a recording that the site can play.")


def keep_voice(store: FileStore, capsule: Capsule, content: bytes) -> None:
    """Put the recording in the private store."""
    if len(content) > MAX_BYTES:
        raise ApiError(413, "voice_too_long", "This recording is larger than 5 MB.")
    kind = recognize(content)
    key = f"capsules/{secrets.token_hex(16)}"
    store.put(key, content, "application/octet-stream")
    capsule.voice_key, capsule.voice_type = key, kind


def forget_voice(db: Session, capsule: Capsule) -> None:
    """Delete the recording once this change is committed."""
    if capsule.voice_key:
        enqueue(db, DELETE, {"key": capsule.voice_key})


class VoiceWork:
    """The part of the work that the worker does. It can run twice."""

    def __init__(self, store: FileStore) -> None:
        self._store = store

    def handlers(self) -> dict[str, Handler]:
        """Return the work by kind."""
        return {DELETE: self._delete}

    def _delete(self, payload: dict[str, Any]) -> None:
        self._store.delete(str(payload["key"]))
