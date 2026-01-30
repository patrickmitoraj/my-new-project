"""Tests for organizer module."""

from pathlib import Path

from smart_sorter.categories import Category
from smart_sorter.organizer import MoveAction, execute_moves, plan_moves


def test_plan_moves_creates_correct_destinations(tmp_source: Path):
    classifications = {
        "report.txt": Category.WORK,
        "invoice.csv": Category.FINANCE,
        "hello.py": Category.CODE,
    }
    actions = plan_moves(classifications, tmp_source)
    by_name = {a.source.name: a for a in actions}

    assert by_name["report.txt"].destination == tmp_source / "Work" / "report.txt"
    assert by_name["invoice.csv"].destination == tmp_source / "Finance" / "invoice.csv"
    assert by_name["hello.py"].destination == tmp_source / "Code" / "hello.py"


def test_plan_moves_skips_missing_files(tmp_source: Path):
    classifications = {"nonexistent.txt": Category.OTHER}
    actions = plan_moves(classifications, tmp_source)
    assert actions == []


def test_conflict_resolution(tmp_source: Path):
    # Create a pre-existing file at the destination to force a conflict.
    dest_dir = tmp_source / "Work"
    dest_dir.mkdir()
    (dest_dir / "report.txt").write_text("existing")

    classifications = {"report.txt": Category.WORK}
    actions = plan_moves(classifications, tmp_source)

    assert len(actions) == 1
    assert actions[0].destination.name == "report_1.txt"


def test_execute_moves_dry_run(tmp_source: Path):
    actions = [
        MoveAction(
            source=tmp_source / "report.txt",
            destination=tmp_source / "Work" / "report.txt",
            category=Category.WORK,
        ),
    ]
    execute_moves(actions, dry_run=True)
    # File should still exist in original location.
    assert (tmp_source / "report.txt").exists()
    assert not (tmp_source / "Work" / "report.txt").exists()


def test_execute_moves_actually_moves(tmp_source: Path):
    actions = [
        MoveAction(
            source=tmp_source / "report.txt",
            destination=tmp_source / "Work" / "report.txt",
            category=Category.WORK,
        ),
    ]
    execute_moves(actions, dry_run=False)
    assert not (tmp_source / "report.txt").exists()
    assert (tmp_source / "Work" / "report.txt").exists()
