"""Runs A_ocpt on a stream and compares the final model with the offline one."""

from collections.abc import Sequence
from dataclasses import dataclass

from ocelescope_module_streaming.algorithms import OnlineOCPT
from ocelescope_module_streaming.evaluation.footprint import Footprint, compare_footprints
from ocelescope_module_streaming.evaluation.scores import Score, compare_graphs, compare_relations
from ocelescope_module_streaming.framework import BufferMonitor, BufferStats, Record, Run
from ocelescope_module_streaming.offline_algorithms.df2 import DF2Graph, Relations, build_ocpt, offline_df2
from ocelescope_module_streaming.stream import StreamItem


@dataclass(frozen=True, slots=True)
class Comparison:
    """The online model compared with the offline one, and what the run needed.

    Attributes:
        scores: Precision and recall of the edges, starts, ends, rel, con, div and def.
        footprint: The footprint scores of the trees, or None if they were not asked for.
        buffers: Evictions, premature evictions and peak size of each buffer.
        peak_references: The largest number of object references in B_div at any time, i.e. the
            sum of the sizes of its object sets.
    """

    scores: dict[str, Score]
    footprint: Footprint | None
    buffers: dict[str, BufferStats]
    peak_references: int


class _ReferenceCounter:
    """Follows the number of object references in B_div."""

    def __init__(self, algorithm: OnlineOCPT) -> None:
        self.peak = 0
        self._current: dict[tuple[str, str, tuple[str, ...]], int] = {}
        self._total = 0
        algorithm.buffers["div"].listeners.append(self._listen)

    def _listen(self, record: Record) -> None:
        self._total -= self._current.pop(record.key, 0)
        if record.kind == "ins":
            self._current[record.key] = len(record.key[2])
            self._total += len(record.key[2])
            self.peak = max(self.peak, self._total)


def compare_online(
    algorithm: OnlineOCPT,
    stream: Sequence[StreamItem],
    offline: tuple[DF2Graph, Relations] | None = None,
    footprints: bool = True,
) -> Comparison:
    """Runs the algorithm on the stream and compares the final model with the offline one.

    Both use the first and last activities of all objects as start and end activities, also of
    objects that are not finished. Without the count filter, they thus only differ because of
    evictions and hash collisions.

    Args:
        algorithm: The algorithm, with empty buffers.
        stream: The whole stream.
        offline: The result of `offline_df2` for the stream, if it is known already.
        footprints: Whether to compare the footprints of the trees, which needs the Rust tool.
    """
    graph, relations = offline or offline_df2(stream)
    monitor, references = BufferMonitor(algorithm), _ReferenceCounter(algorithm)
    Run(algorithm).feed(stream)
    footprint = None
    if footprints:
        footprint = compare_footprints(algorithm.emit(), build_ocpt(graph, relations))
    return Comparison(
        scores={
            **compare_graphs(algorithm.graph(), graph),
            **compare_relations(algorithm.relations(), relations),
        },
        footprint=footprint,
        buffers={name: monitor.stats[name] for name in algorithm.buffers},
        peak_references=references.peak,
    )
