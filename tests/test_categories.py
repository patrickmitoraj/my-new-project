"""Tests for categories module."""

from smart_sorter.categories import EXTENSION_CATEGORY_MAP, KEYWORD_PATTERNS, Category


def test_category_values():
    names = [c.value for c in Category]
    assert "Work" in names
    assert "Finance" in names
    assert "Other" in names


def test_extension_map_covers_common_types():
    assert EXTENSION_CATEGORY_MAP[".zip"] == Category.ARCHIVES
    assert EXTENSION_CATEGORY_MAP[".mp4"] == Category.MEDIA
    assert EXTENSION_CATEGORY_MAP[".jpg"] == Category.IMAGES
    assert EXTENSION_CATEGORY_MAP[".png"] == Category.IMAGES


def test_keyword_patterns_non_empty():
    for cat, keywords in KEYWORD_PATTERNS.items():
        assert len(keywords) > 0, f"{cat} has no keywords"


def test_category_is_str_enum():
    assert isinstance(Category.WORK, str)
    assert Category.WORK == "Work"
