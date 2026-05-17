"""Small helpers for preserving micro-study command provenance."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def current_command() -> list[str]:
    return [sys.executable, *sys.argv]


def append_command_log(
    path: Path,
    *,
    returncode: int,
    accepted_returncodes: tuple[int, ...] = (0,),
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "cmd": current_command(),
        "cwd": str(Path.cwd()),
        "accepted_returncodes": list(accepted_returncodes),
        "returncode": returncode,
    }
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=True) + "\n")
