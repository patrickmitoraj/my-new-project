"""File movement planning, conflict resolution, and execution."""

from __future__ import annotations

import logging
import shutil
from dataclasses import dataclass
from pathlib import Path

from smart_sorter.categories import Category

logger = logging.getLogger(__name__)


@dataclass
class MoveAction:
    source: Path
    destination: Path
    category: Category


def plan_moves(
    classifications: dict[str, Category],
    source_dir: Path,
) -> list[MoveAction]:
    """Compute destination paths for every classified file.

    Destinations follow the pattern: source_dir / CategoryName / filename.
    Conflicts are resolved by appending _1, _2, ... suffixes.
    """
    actions: list[MoveAction] = []
    # Track planned destinations so we can resolve conflicts within a single run.
    planned_destinations: set[Path] = set()

    for filename, category in sorted(classifications.items()):
        src = source_dir / filename
        if not src.exists():
            logger.warning("source file missing, skipping: %s", src)
            continue

        dest_dir = source_dir / category.value
        dest = dest_dir / filename
        dest = _resolve_conflict(dest, planned_destinations)
        planned_destinations.add(dest)
        actions.append(MoveAction(source=src, destination=dest, category=category))

    return actions


def execute_moves(actions: list[MoveAction], *, dry_run: bool = False) -> None:
    """Move files to their destinations, or print the plan if *dry_run*."""
    for action in actions:
        if dry_run:
            logger.info("[DRY RUN] %s -> %s", action.source.name, action.destination)
            continue

        try:
            action.destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(action.source), str(action.destination))
            logger.info("moved %s -> %s", action.source.name, action.destination)
        except OSError:
            logger.exception("failed to move %s", action.source.name)


def _resolve_conflict(dest: Path, planned: set[Path]) -> Path:
    """Append _1, _2, ... to the stem until the path is unique on disk and in *planned*."""
    if not dest.exists() and dest not in planned:
        return dest

    stem = dest.stem
    suffix = dest.suffix
    parent = dest.parent
    counter = 1
    while True:
        candidate = parent / f"{stem}_{counter}{suffix}"
        if not candidate.exists() and candidate not in planned:
            return candidate
        counter += 1
