"""Tests for scanner module."""

from pathlib import Path

from smart_sorter.categories import Category
from smart_sorter.scanner import FileInfo, scan_directory


def test_scan_skips_ds_store(tmp_source: Path):
    files = scan_directory(tmp_source)
    names = [f.name for f in files]
    assert ".DS_Store" not in names


def test_scan_finds_all_regular_files(tmp_source: Path):
    files = scan_directory(tmp_source)
    names = {f.name for f in files}
    assert "report.txt" in names
    assert "hello.py" in names
    assert "photo.jpg" in names


def test_quick_category_for_known_extensions(tmp_source: Path):
    files = scan_directory(tmp_source)
    by_name = {f.name: f for f in files}
    assert by_name["photo.jpg"].quick_category == Category.IMAGES
    assert by_name["song.mp3"].quick_category == Category.MEDIA
    assert by_name["backup.zip"].quick_category == Category.ARCHIVES


def test_text_files_have_no_quick_category(tmp_source: Path):
    files = scan_directory(tmp_source)
    by_name = {f.name: f for f in files}
    assert by_name["report.txt"].quick_category is None
    assert by_name["hello.py"].quick_category is None


def test_text_snippet_extracted(tmp_source: Path):
    files = scan_directory(tmp_source)
    by_name = {f.name: f for f in files}
    assert "meeting" in by_name["report.txt"].content_snippet
    assert "import" in by_name["hello.py"].content_snippet


def test_binary_detection(tmp_source: Path):
    files = scan_directory(tmp_source)
    by_name = {f.name: f for f in files}
    # .txt and .py should not be binary
    assert by_name["report.txt"].is_binary is False
    assert by_name["hello.py"].is_binary is False
