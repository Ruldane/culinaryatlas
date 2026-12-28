"""Carry the photos from and to a backup, as one stream."""

import io
import tarfile
from typing import IO

from app.infrastructure.storage import FileStore

# The other files are photos of pantries, which live for minutes and belong in no backup.
KEPT = "photos/"


def write_archive(store: FileStore, output: IO[bytes]) -> int:
    """Write every photo into a tar file, and return how many there are."""
    count = 0
    with tarfile.open(fileobj=output, mode="w|") as archive:
        for key in store.list(KEPT):
            content = store.get(key)
            if content is None:
                # Deleted since the list was read.
                continue
            entry = tarfile.TarInfo(key)
            entry.size = len(content)
            archive.addfile(entry, io.BytesIO(content))
            count += 1
    return count


def read_archive(store: FileStore, source: IO[bytes]) -> int:
    """Put back every photo of a tar file. Nothing is written on the disk of this computer."""
    count = 0
    with tarfile.open(fileobj=source, mode="r|") as archive:
        for entry in archive:
            content = archive.extractfile(entry)
            if content is None or not entry.name.startswith(KEPT):
                raise ValueError("This file is not a backup of the photos.")
            store.put(entry.name, content.read(), "image/webp")
            count += 1
    return count
