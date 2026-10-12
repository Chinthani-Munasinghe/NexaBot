"""
Helper utilities for text preprocessing, JSON operations, and date/time formatting.
Follows clean separation of concerns and standard library only.
"""

from datetime import datetime
import json
import logging
from pathlib import Path
import re
from typing import Any, List, Optional

logger = logging.getLogger(__name__)

# Common English contraction mappings to improve rule matching
CONTRACTIONS = {
    r"\bwhat's\b": "what is",
    r"\bwho's\b": "who is",
    r"\bhow's\b": "how is",
    r"\bwhere's\b": "where is",
    r"\bthere's\b": "there is",
    r"\bit's\b": "it is",
    r"\bi'm\b": "i am",
    r"\byou're\b": "you are",
    r"\bthey're\b": "they are",
    r"\bwe're\b": "we are",
    r"\bcan't\b": "cannot",
    r"\bdon't\b": "do not",
    r"\bdoesn't\b": "does not",
    r"\bdidn't\b": "did not",
    r"\bwon't\b": "will not",
    r"\bwouldn't\b": "would not",
    r"\bshouldn't\b": "should not",
    r"\bcouldn't\b": "could not",
    r"\bisn't\b": "is not",
    r"\baren't\b": "are not",
    r"\bwasn't\b": "was not",
    r"\bweren't\b": "were not",
    r"\blet's\b": "let us",
}


def normalize_text(text: str, keep_math_symbols: bool = True) -> str:
    """
    Normalizes input text for intent matching.
    
    Steps:
    1. Strip leading and trailing whitespace.
    2. Convert to lowercase.
    3. Expand standard contractions (e.g. what's -> what is).
    4. Remove conversational punctuation (e.g. !, ?, ", ;) while preserving
       spaces and, optionally, arithmetic characters (+, -, *, /, ^, %, (, )).
    5. Collapse multiple whitespace characters into a single space.
    """
    if not text:
        return ""

    # Convert to lowercase
    normalized = text.strip().lower()

    # Expand contractions
    for pattern, replacement in CONTRACTIONS.items():
        normalized = re.sub(pattern, replacement, normalized)

    # Remove unwanted punctuation
    if keep_math_symbols:
        # Keep letters, digits, whitespace, and basic math symbols
        normalized = re.sub(r"[^\w\s\+\-\*\/\^\%\(\)\.]", " ", normalized)
    else:
        # Keep only letters, digits, and whitespace
        normalized = re.sub(r"[^\w\s]", " ", normalized)

    # Replace multiple spaces with a single space and strip
    normalized = re.sub(r"\s+", " ", normalized).strip()
    return normalized


def tokenize(text: str) -> List[str]:
    """Tokenize normalized text into unique meaningful words."""
    normalized = normalize_text(text, keep_math_symbols=False)
    if not normalized:
        return []
    return [token for token in normalized.split(" ") if token]


def get_current_timestamp() -> str:
    """Returns ISO-like timestamp string: YYYY-MM-DD HH:MM:SS."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def get_time_string() -> str:
    """Returns friendly current local time string, e.g., '10:15 PM'."""
    return datetime.now().strftime("%I:%M %p")


def get_date_string() -> str:
    """Returns friendly current local date string, e.g., 'Monday, October 12, 2026'."""
    return datetime.now().strftime("%A, %B %d, %Y")


def load_json_file(file_path: Path, default: Optional[Any] = None) -> Any:
    """
    Safely loads a JSON file from disk.
    If the file does not exist, is invalid, or cannot be read,
    returns the provided default and logs a warning.
    """
    path = Path(file_path)
    if not path.exists():
        logger.warning(f"File not found: {path}. Using default.")
        return default

    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        logger.error(f"JSON decode error in {path}: {e}")
        return default
    except Exception as e:
        logger.error(f"Error reading {path}: {e}")
        return default


def save_json_file(file_path: Path, data: Any) -> bool:
    """
    Safely saves data to a JSON file.
    Creates parent directories if necessary.
    """
    path = Path(file_path)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        logger.error(f"Failed to save JSON to {path}: {e}")
        return False
