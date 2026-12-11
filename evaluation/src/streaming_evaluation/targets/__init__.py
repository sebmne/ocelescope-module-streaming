"""Evaluation targets: how the runs of an algorithm are compared with its unbounded run.

A target tells the pipeline two things about an algorithm:

    observe   what to take from a finished run, e.g. its model, or intermediate structures;
    compare   the measures of the observation of a budgeted run against that of the unbounded run.

Each target is registered for the keys of the algorithms it evaluates. Supporting a new algorithm
means registering it in the framework and registering a target for it here (or reusing one for the
same kind of model). Importing this package registers the targets.
"""

# Importing the modules registers their targets.
from streaming_evaluation.targets import ocdfg, ocpn, ocpt, totem  # noqa: E402, F401, I001
from streaming_evaluation.targets.registry import TARGETS, Target, UnknownTarget, register_target, target_for

__all__ = ["TARGETS", "Target", "UnknownTarget", "register_target", "target_for"]
