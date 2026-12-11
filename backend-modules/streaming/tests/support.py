"""Shared test data: the running example of the paper and the bundled container-logistics log."""

import random
from pathlib import Path

from ocelescope_module_streaming.stream import Event, O2OUpdate, Relation, StreamItem, event

ORDER, ITEM = "order", "item"

EXAMPLE_KEY_ORDER = {key: index for index, key in enumerate(["o1", "o2", "o3", "i1", "i2", "i3"])}.__getitem__
"""The order on the objects of S_ex that Example "Bounded Run" fixes for breaking ties."""

LOG_PATH = Path(__file__).resolve().parents[3] / "data" / "event_logs" / "logistics.db"


def running_example() -> list[StreamItem]:
    """S_ex of the paper (Example "Running Example"), with timestamp i for item i."""
    spec = [
        ("place", ["o1", "i1"]),
        ("place", ["o2", "i2"]),
        ("pick", ["i1"]),
        ("pay", ["o1"]),
        ("ship", ["o1", "i1"]),
        ("pick", ["i2"]),
        ("place", ["o3", "i3"]),
        ("pay", ["o2"]),
        ("ship", ["o2", "i2"]),
    ]
    return [
        event(activity, [(o, ORDER if o.startswith("o") else ITEM) for o in objects], position)
        for position, (activity, objects) in enumerate(spec, start=1)
    ]


def random_stream(seed: int, length: int = 60, objects: int = 12) -> list[StreamItem]:
    """A random well-formed stream with four activities and three object types. Each event has one
    to four objects, chosen from a window that moves over the objects."""
    rng = random.Random(seed)
    pool = [(f"{'cio'[index % 3]}{index}", ("customer", ITEM, ORDER)[index % 3]) for index in range(objects)]
    stream = []
    for position in range(1, length + 1):
        low = (position - 1) * max(1, objects - 5) // length
        window = pool[low : low + 6]
        stream.append(event(rng.choice("abcd"), rng.sample(window, rng.randint(1, min(4, len(window)))), position))
    return stream


def totem_edge_cases() -> list[StreamItem]:
    """e1 ships o1 as both shipper and forwarder; i2 is related to o1 by an O2O update only."""
    employee = "employee"
    ship = Event(
        "ship",
        (Relation("o1", ORDER), Relation("e1", employee, "shipper"), Relation("e1", employee, "forwarder")),
    )
    return [
        event("place", [("o1", ORDER), ("i1", ITEM)], 1),
        StreamItem(ship, 2),
        StreamItem(O2OUpdate("o1", ORDER, "contains", "i2", ITEM), 3),
        event("pay", [("o1", ORDER)], 4),
    ]
