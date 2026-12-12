"""The log catalog (`data/event_logs.json`) and the streams replayed from its logs."""

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from ocelescope import OCEL
from ocelescope_module_streaming.stream import StreamItem, StreamOptions
from ocelescope_module_streaming.stream.ocel import ocel_stream


@dataclass(frozen=True, slots=True)
class LogEntry:
    """A log of the catalog.

    Attributes:
        key: The key of the log in the catalog.
        name: A human-readable name.
        path: The DuckDB file of the log.
    """

    key: str
    name: str
    path: Path


class UnknownLog(LookupError):
    def __init__(self, key: str, catalog: Path) -> None:
        super().__init__(f"{catalog} has no log {key}")


def read_catalog(path: Path) -> dict[str, LogEntry]:
    """The logs of a catalog file by key."""
    content = json.loads(path.read_text())
    base = path.parent / content.get("base_path", ".")
    return {
        entry["key"]: LogEntry(entry["key"], entry.get("name", entry["key"]), (base / entry["file"]).resolve())
        for entry in content["event_logs"]
    }


def select_logs(catalog: Path, keys: list[str] | str) -> list[LogEntry]:
    """The logs with the given keys, or all logs of the catalog for "all".

    Raises:
        UnknownLog: If a key is not in the catalog.
    """
    logs = read_catalog(catalog)
    if keys == "all":
        return list(logs.values())
    missing = [key for key in keys if key not in logs]
    if missing:
        raise UnknownLog(missing[0], catalog)
    return [logs[key] for key in keys]


def load_stream(path: Path, options: StreamOptions) -> tuple[StreamItem, ...]:
    """The stream of a log with the item kinds an algorithm uses.

    Only the last stream is cached per process: a stream of a large log takes gigabytes, and the
    runner hands a process the workpieces of one stream in a row."""
    return _load_stream(path, options.model_dump_json())


@lru_cache(maxsize=1)
def _load_stream(path: Path, options: str) -> tuple[StreamItem, ...]:
    ocel = OCEL.read_duckdb(str(path), read_only=True)
    with ocel_stream(ocel, StreamOptions.model_validate_json(options)) as items:
        return tuple(items)
