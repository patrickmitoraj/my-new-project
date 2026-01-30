"""Shared fixtures for Smart Sorter tests."""

from __future__ import annotations

from pathlib import Path

import pytest


@pytest.fixture()
def tmp_source(tmp_path: Path) -> Path:
    """Create a temp directory with sample files for testing."""
    # Text files
    (tmp_path / "report.txt").write_text("Quarterly meeting agenda and project milestones.")
    (tmp_path / "invoice.csv").write_text("date,amount,description\n2024-01-15,500.00,consulting invoice payment")
    (tmp_path / "hello.py").write_text("#!/usr/bin/env python3\nimport sys\n\ndef main():\n    print('hello')\n")
    (tmp_path / "notes.md").write_text("# Introduction\nSummary of the chapter and conclusion.")

    # Binary / extension-only files (create empty stubs)
    (tmp_path / "photo.jpg").write_bytes(b"\xff\xd8\xff\xe0" + b"\x00" * 20)
    (tmp_path / "song.mp3").write_bytes(b"ID3" + b"\x00" * 20)
    (tmp_path / "backup.zip").write_bytes(b"PK\x03\x04" + b"\x00" * 20)

    # Skip-list file
    (tmp_path / ".DS_Store").write_bytes(b"\x00" * 10)

    return tmp_path
