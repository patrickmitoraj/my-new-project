"""LLM batch classification with keyword fallback."""

from __future__ import annotations

import logging
import re
from typing import TYPE_CHECKING

from smart_sorter.categories import KEYWORD_PATTERNS, Category
from smart_sorter.config import CLAUDE_MODEL, LLM_BATCH_SIZE

if TYPE_CHECKING:
    from smart_sorter.scanner import FileInfo

logger = logging.getLogger(__name__)

_VALID_CATEGORIES = {c.value for c in Category}

_SYSTEM_PROMPT = (
    "You are a file classifier. For each file described below, reply with ONLY "
    "a line in the format:\n"
    "  NUMBER: CATEGORY\n"
    "Valid categories: Work, Finance, Images, Code, Documents, Media, Archives, Other.\n"
    "Do not add any other text."
)


def classify_files(files: list[FileInfo], api_key: str | None) -> dict[str, Category]:
    """Return a mapping of filename -> Category for every file in *files*.

    Files that already have a quick_category are used directly.
    Remaining files are classified via the LLM (if an API key is available)
    or via keyword matching as a fallback.
    """
    result: dict[str, Category] = {}
    ambiguous: list[FileInfo] = []

    for f in files:
        if f.quick_category is not None:
            result[f.name] = f.quick_category
        else:
            ambiguous.append(f)

    if not ambiguous:
        return result

    if api_key:
        llm_results = _classify_with_llm(ambiguous, api_key)
        if llm_results is not None:
            result.update(llm_results)
            return result
        logger.warning("LLM classification failed; falling back to keywords")

    # Keyword fallback
    for f in ambiguous:
        result[f.name] = _classify_with_keywords(f)

    return result


# ------------------------------------------------------------------
# LLM path
# ------------------------------------------------------------------

def _classify_with_llm(files: list[FileInfo], api_key: str) -> dict[str, Category] | None:
    """Classify *files* in batches via the Anthropic API. Returns None on any error."""
    try:
        import anthropic
    except ImportError:
        logger.warning("anthropic package not installed; skipping LLM classification")
        return None

    client = anthropic.Anthropic(api_key=api_key)
    result: dict[str, Category] = {}

    for batch_start in range(0, len(files), LLM_BATCH_SIZE):
        batch = files[batch_start : batch_start + LLM_BATCH_SIZE]
        user_text = _build_batch_prompt(batch, batch_start)

        try:
            response = client.messages.create(
                model=CLAUDE_MODEL,
                max_tokens=1024,
                system=_SYSTEM_PROMPT,
                messages=[{"role": "user", "content": user_text}],
            )
        except Exception:
            logger.exception("Anthropic API call failed")
            return None

        content_text = response.content[0].text if response.content else ""
        parsed = _parse_llm_response(content_text, batch, batch_start)
        if parsed is None:
            return None
        result.update(parsed)

    return result


def _build_batch_prompt(batch: list[FileInfo], start_index: int) -> str:
    lines: list[str] = []
    for i, f in enumerate(batch, start=start_index + 1):
        snippet = f.content_snippet[:500] if f.content_snippet else "(binary or empty)"
        lines.append(f"FILE {i}: {f.name}\nExtension: {f.extension or 'none'}\nSnippet:\n{snippet}\n")
    return "\n".join(lines)


def _parse_llm_response(
    text: str,
    batch: list[FileInfo],
    start_index: int,
) -> dict[str, Category] | None:
    """Parse 'NUMBER: CATEGORY' lines. Returns None if parsing fails completely."""
    result: dict[str, Category] = {}
    pattern = re.compile(r"(\d+)\s*:\s*(\w+)")

    for match in pattern.finditer(text):
        num = int(match.group(1))
        cat_str = match.group(2)
        idx = num - start_index - 1
        if 0 <= idx < len(batch) and cat_str in _VALID_CATEGORIES:
            result[batch[idx].name] = Category(cat_str)

    # Fill any missing entries with Other.
    for i, f in enumerate(batch):
        if f.name not in result:
            logger.debug("LLM did not classify %s; defaulting to Other", f.name)
            result[f.name] = Category.OTHER

    return result


# ------------------------------------------------------------------
# Keyword fallback
# ------------------------------------------------------------------

def _classify_with_keywords(file_info: FileInfo) -> Category:
    """Count keyword hits against the file's content snippet and name."""
    text = (file_info.content_snippet + " " + file_info.name).lower()
    best_cat = Category.OTHER
    best_score = 0

    for cat, keywords in KEYWORD_PATTERNS.items():
        score = sum(1 for kw in keywords if kw.lower() in text)
        if score > best_score:
            best_score = score
            best_cat = cat

    return best_cat
