"""Tests for classifier module."""

from pathlib import Path
from unittest.mock import MagicMock, patch

from smart_sorter.categories import Category
from smart_sorter.classifier import (
    _classify_with_keywords,
    _parse_llm_response,
    classify_files,
)
from smart_sorter.scanner import FileInfo


def _make_file_info(name: str, snippet: str = "", quick: Category | None = None) -> FileInfo:
    return FileInfo(
        path=Path(f"/tmp/{name}"),
        name=name,
        extension=Path(name).suffix.lower(),
        size=100,
        content_snippet=snippet,
        quick_category=quick,
    )


def test_quick_category_passthrough():
    files = [
        _make_file_info("pic.jpg", quick=Category.IMAGES),
        _make_file_info("song.mp3", quick=Category.MEDIA),
    ]
    result = classify_files(files, api_key=None)
    assert result["pic.jpg"] == Category.IMAGES
    assert result["song.mp3"] == Category.MEDIA


def test_keyword_fallback_no_api_key():
    files = [
        _make_file_info("budget.txt", snippet="invoice payment salary tax expense"),
    ]
    result = classify_files(files, api_key=None)
    assert result["budget.txt"] == Category.FINANCE


def test_keyword_classification_code():
    info = _make_file_info("app.js", snippet="import React from 'react';\nconst App = () => {}")
    assert _classify_with_keywords(info) == Category.CODE


def test_keyword_classification_work():
    info = _make_file_info("notes.txt", snippet="meeting agenda project deadline milestone sprint")
    assert _classify_with_keywords(info) == Category.WORK


def test_keyword_classification_other():
    info = _make_file_info("random.txt", snippet="xyzzy foobar baz quux")
    assert _classify_with_keywords(info) == Category.OTHER


def test_parse_llm_response_valid():
    batch = [
        _make_file_info("a.txt"),
        _make_file_info("b.txt"),
    ]
    text = "1: Work\n2: Finance\n"
    result = _parse_llm_response(text, batch, start_index=0)
    assert result is not None
    assert result["a.txt"] == Category.WORK
    assert result["b.txt"] == Category.FINANCE


def test_parse_llm_response_missing_entry_defaults_to_other():
    batch = [
        _make_file_info("a.txt"),
        _make_file_info("b.txt"),
    ]
    text = "1: Code\n"
    result = _parse_llm_response(text, batch, start_index=0)
    assert result is not None
    assert result["a.txt"] == Category.CODE
    assert result["b.txt"] == Category.OTHER


def test_parse_llm_response_invalid_category_skipped():
    batch = [_make_file_info("a.txt")]
    text = "1: InvalidCategory\n"
    result = _parse_llm_response(text, batch, start_index=0)
    assert result is not None
    assert result["a.txt"] == Category.OTHER
