"""CLI entry point: 5-phase pipeline (Scan -> Classify -> Plan -> Report -> Execute)."""

from __future__ import annotations

import argparse
import logging
import os
import sys
from collections import Counter
from pathlib import Path

from smart_sorter.classifier import classify_files
from smart_sorter.organizer import execute_moves, plan_moves
from smart_sorter.scanner import scan_directory


def main(argv: list[str] | None = None) -> None:
    args = _parse_args(argv)
    _setup_logging(verbose=args.verbose)
    logger = logging.getLogger(__name__)

    source = Path(args.source).expanduser().resolve()
    if not source.is_dir():
        logger.error("source directory does not exist: %s", source)
        sys.exit(1)

    api_key = args.api_key or os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        logger.info("No API key provided; using keyword-based classification")

    # Phase 1: Scan
    logger.info("Scanning %s ...", source)
    files = scan_directory(source)
    if not files:
        logger.info("No files found in %s", source)
        return
    logger.info("Found %d file(s)", len(files))

    # Phase 2: Classify
    logger.info("Classifying files ...")
    classifications = classify_files(files, api_key)

    # Phase 3: Plan
    actions = plan_moves(classifications, source)
    if not actions:
        logger.info("Nothing to move.")
        return

    # Phase 4: Report
    counts: Counter[str] = Counter()
    for action in actions:
        counts[action.category.value] += 1
    logger.info("Classification summary:")
    for cat, count in sorted(counts.items()):
        logger.info("  %-12s %d file(s)", cat, count)

    if args.verbose:
        logger.debug("Planned moves:")
        for action in actions:
            logger.debug("  %s -> %s", action.source.name, action.destination)

    # Phase 5: Execute
    execute_moves(actions, dry_run=args.dry_run)

    if args.dry_run:
        logger.info("Dry run complete. No files were moved.")
    else:
        logger.info("Done. %d file(s) organized.", len(actions))


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="smart-sorter",
        description="Organize files by content, not just extension.",
    )
    parser.add_argument(
        "--source",
        default="~/Downloads",
        help="Directory to organize (default: ~/Downloads)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview moves without touching files",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Show classification details",
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="Anthropic API key (default: ANTHROPIC_API_KEY env var)",
    )
    return parser.parse_args(argv)


def _setup_logging(*, verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        format="%(message)s",
        level=level,
        stream=sys.stderr,
    )
