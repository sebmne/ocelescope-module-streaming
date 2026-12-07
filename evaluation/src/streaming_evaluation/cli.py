"""Command line: `streaming-eval run EXPERIMENT.toml` and `streaming-eval report FOLDER`.

`run` runs the workpieces of an experiment that are not stored yet and then writes the report.
`report` remakes the report of a results folder without running anything.
"""

import argparse
import logging
from pathlib import Path

from streaming_evaluation.config import load_experiment
from streaming_evaluation.report import make_report
from streaming_evaluation.results import read_results
from streaming_evaluation.runner import run_experiment


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(prog="streaming-eval", description=__doc__)
    commands = root.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="run an experiment and write its report")
    run.add_argument("experiment", type=Path, help="the experiment file (TOML)")
    run.add_argument(
        "--workers", type=int, default=None, help="number of processes (default: the experiment's, else all cores)"
    )
    run.add_argument("--force", action="store_true", help="also rerun workpieces that are stored already")
    report = commands.add_parser("report", help="remake the report of a results folder")
    report.add_argument("results", type=Path, help="the results folder of an experiment")
    return root


def main(argv: list[str] | None = None) -> None:
    arguments = parser().parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    if arguments.command == "run":
        experiment = load_experiment(arguments.experiment)
        frame = run_experiment(experiment, arguments.workers, arguments.force)
        folder = experiment.output_folder
    else:
        folder = arguments.results
        frame = read_results(folder)
    print(make_report(frame, folder))


if __name__ == "__main__":
    main()
