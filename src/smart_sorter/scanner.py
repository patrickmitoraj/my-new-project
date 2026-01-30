"""File discovery, binary detection, and content extraction."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path

from smart_sorter.categories import EXTENSION_CATEGORY_MAP, Category
from smart_sorter.config import MAX_TEXT_READ_BYTES, SKIP_NAMES

logger = logging.getLogger(__name__)


@dataclass
class FileInfo:
    path: Path
    name: str
    extension: str
    size: int
    is_binary: bool = False
    content_snippet: str = ""
    exif_summary: str = ""
    quick_category: Category | None = None


def scan_directory(source: Path) -> list[FileInfo]:
    """Walk *source* (non-recursively) and return a FileInfo for every regular file."""
    files: list[FileInfo] = []
    for entry in sorted(source.iterdir()):
        if not entry.is_file() or entry.name in SKIP_NAMES:
            continue
        info = _build_file_info(entry)
        files.append(info)
        logger.debug("scanned %s  quick=%s  binary=%s", info.name, info.quick_category, info.is_binary)
    return files


def _build_file_info(path: Path) -> FileInfo:
    ext = path.suffix.lower()
    info = FileInfo(
        path=path,
        name=path.name,
        extension=ext,
        size=path.stat().st_size,
    )

    # Quick-category: skip content extraction for files classifiable by extension.
    quick = EXTENSION_CATEGORY_MAP.get(ext)
    if quick is not None:
        info.quick_category = quick
        # Still try EXIF for images.
        if quick == Category.IMAGES:
            info.exif_summary = _extract_exif_summary(path)
        return info

    # Determine binary vs text, then extract a snippet.
    info.is_binary = _is_binary(path)
    if not info.is_binary:
        info.content_snippet = _extract_text_snippet(path)

    return info


def _is_binary(path: Path) -> bool:
    """Return True if the first chunk contains a null byte."""
    try:
        chunk = path.read_bytes()[:1024]
        return b"\x00" in chunk
    except OSError:
        return True


def _extract_text_snippet(path: Path) -> str:
    """Read up to MAX_TEXT_READ_BYTES of text, trying UTF-8 then latin-1."""
    raw = b""
    try:
        with open(path, "rb") as fh:
            raw = fh.read(MAX_TEXT_READ_BYTES)
    except OSError:
        return ""

    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("latin-1", errors="replace")


def _extract_exif_summary(path: Path) -> str:
    """Return a short EXIF summary (Make, Model, DateTime) using Pillow."""
    try:
        from PIL import Image
        from PIL.ExifTags import TAGS

        img = Image.open(path)
        exif_data = img.getexif()
        if not exif_data:
            return ""

        tag_map = {v: k for k, v in TAGS.items()}
        parts: list[str] = []
        for label in ("Make", "Model", "DateTime"):
            tag_id = tag_map.get(label)
            if tag_id is not None and tag_id in exif_data:
                parts.append(f"{label}={exif_data[tag_id]}")
        return "; ".join(parts)
    except Exception:
        return ""
