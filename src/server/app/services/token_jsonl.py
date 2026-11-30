"""Bounded incremental reads of append-only agent usage logs."""
from __future__ import annotations

import copy
import json
import logging
import threading
from pathlib import Path
from typing import Callable

logger = logging.getLogger(__name__)


class JsonlUsageCache:
    """Cache complete lines; evaluate an unterminated final line provisionally."""

    def __init__(self, max_files: int = 256):
        self._max_files = max_files
        self._entries: dict = {}
        self._lock = threading.RLock()

    @staticmethod
    def _consume(line: bytes, state: dict, consume: Callable) -> dict:
        try:
            event = json.loads(line)
            candidate = copy.deepcopy(state)
            consume(candidate, event)
            return candidate
        except (ValueError, TypeError, AttributeError, KeyError):
            logger.debug("Ignoring malformed usage event", exc_info=True)
            return state

    def read(self, path: Path, state_init: Callable, consume: Callable) -> dict:
        key = (str(path.absolute()), consume)
        with self._lock:
            stat = path.stat()
            identity = (stat.st_dev, stat.st_ino)
            entry = self._entries.get(key)
            if (entry is None or entry["identity"] != identity
                    or stat.st_size < entry["size"]
                    or (stat.st_size == entry["size"] and stat.st_mtime_ns != entry["mtime"])):
                entry = {"identity": identity, "offset": 0, "state": state_init()}
            state = entry["state"]
            offset = entry["offset"]
            tail = b""
            if stat.st_size > offset:
                with path.open("rb") as stream:
                    stream.seek(offset)
                    for line in stream:
                        if not line.endswith(b"\n"):
                            tail = line
                            break
                        state = self._consume(line, state, consume)
                        offset += len(line)
            entry.update(state=state, offset=offset, size=stat.st_size, mtime=stat.st_mtime_ns)
            if key in self._entries or len(self._entries) < self._max_files:
                self._entries[key] = entry
            elif self._entries:
                # Keep large files cached without cycling every entry out when
                # a directory scan contains more files than the cache can hold.
                smallest = min(self._entries, key=lambda item: self._entries[item]["size"])
                if entry["size"] > self._entries[smallest]["size"]:
                    del self._entries[smallest]
                    self._entries[key] = entry
            if tail:
                state = self._consume(tail, state, consume)
            return copy.deepcopy(state)


usage_cache = JsonlUsageCache()
