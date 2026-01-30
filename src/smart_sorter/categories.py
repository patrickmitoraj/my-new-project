"""Category definitions, extension mappings, and keyword patterns."""

from enum import Enum


class Category(str, Enum):
    WORK = "Work"
    FINANCE = "Finance"
    IMAGES = "Images"
    CODE = "Code"
    DOCUMENTS = "Documents"
    MEDIA = "Media"
    ARCHIVES = "Archives"
    OTHER = "Other"


# Extensions that can be classified without reading content.
EXTENSION_CATEGORY_MAP: dict[str, Category] = {
    # Archives
    ".zip": Category.ARCHIVES,
    ".tar": Category.ARCHIVES,
    ".gz": Category.ARCHIVES,
    ".bz2": Category.ARCHIVES,
    ".xz": Category.ARCHIVES,
    ".7z": Category.ARCHIVES,
    ".rar": Category.ARCHIVES,
    ".dmg": Category.ARCHIVES,
    ".iso": Category.ARCHIVES,
    # Media - video
    ".mp4": Category.MEDIA,
    ".mkv": Category.MEDIA,
    ".avi": Category.MEDIA,
    ".mov": Category.MEDIA,
    ".wmv": Category.MEDIA,
    ".flv": Category.MEDIA,
    ".webm": Category.MEDIA,
    # Media - audio
    ".mp3": Category.MEDIA,
    ".wav": Category.MEDIA,
    ".flac": Category.MEDIA,
    ".aac": Category.MEDIA,
    ".ogg": Category.MEDIA,
    ".m4a": Category.MEDIA,
    # Images
    ".jpg": Category.IMAGES,
    ".jpeg": Category.IMAGES,
    ".png": Category.IMAGES,
    ".gif": Category.IMAGES,
    ".bmp": Category.IMAGES,
    ".tiff": Category.IMAGES,
    ".tif": Category.IMAGES,
    ".webp": Category.IMAGES,
    ".svg": Category.IMAGES,
    ".ico": Category.IMAGES,
    ".heic": Category.IMAGES,
    ".heif": Category.IMAGES,
    ".raw": Category.IMAGES,
    ".cr2": Category.IMAGES,
    ".nef": Category.IMAGES,
}

# Keyword patterns for fallback classification (no API key / API failure).
KEYWORD_PATTERNS: dict[Category, list[str]] = {
    Category.WORK: [
        "meeting", "agenda", "minutes", "project", "deadline", "deliverable",
        "stakeholder", "roadmap", "milestone", "sprint", "standup", "okr",
        "quarterly", "presentation", "proposal", "memo", "report", "brief",
        "strategy", "onboarding", "employee", "hr", "hiring", "resume",
        "cover letter", "performance", "review", "team",
    ],
    Category.FINANCE: [
        "invoice", "receipt", "tax", "payment", "salary", "bank", "account",
        "balance", "transaction", "expense", "budget", "revenue", "profit",
        "loss", "statement", "1099", "w2", "w-2", "401k", "ira", "mortgage",
        "loan", "interest", "dividend", "stock", "portfolio", "insurance",
        "claim", "deductible", "refund", "billing",
    ],
    Category.CODE: [
        "import ", "from ", "def ", "class ", "function ", "const ", "let ",
        "var ", "return ", "if __name__", "#!/", "require(", "module.exports",
        "<html", "<!doctype", "package ", "public static", "#include",
        "using namespace", "fn main", "func ", "async ", "await ",
    ],
    Category.DOCUMENTS: [
        "dear ", "sincerely", "regards", "to whom", "attached", "please find",
        "summary", "introduction", "conclusion", "abstract", "chapter",
        "table of contents", "references", "bibliography", "appendix",
        "essay", "article", "paper", "thesis", "dissertation", "notes",
    ],
}
