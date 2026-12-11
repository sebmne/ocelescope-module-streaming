"""Evaluation pipeline for the streaming algorithms of `ocelescope_module_streaming`.

A workpiece (S, A, H) is a stream, an algorithm and a heuristic. For each workpiece, the pipeline
runs A on S without evictions to find the peaks of its buffers and the reference model, then runs it
with the memory budget f * M_H (M_H: the memory H needs to hold every peak) for every budget
fraction f, compares each final model with the reference, and times every event of each run.

    config     experiments as TOML files
    logs       the log catalog and the replayed streams
    budget     memory, M_H and the allocation of a budget to the buffers
    targets    per algorithm: what is compared and the measures
    pipeline   the sweep of one workpiece
    runner     all workpieces of an experiment, in parallel and resumable
    results    the tidy results table
    report     figures and report.md
"""
