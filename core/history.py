import os
import json
import re
from typing import Set, List

HISTORY_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
HISTORY_FILE = os.path.join(HISTORY_DIR, "seen_keywords.json")

def _normalize(kw: str) -> str:
    kw = kw.lower()
    kw = re.sub(r'[^\w\s]', '', kw)
    kw = re.sub(r'\s+', ' ', kw)
    return kw.strip()

def load_seen_keywords() -> Set[str]:
    """Loads set of previously discovered/analyzed keywords."""
    if not os.path.exists(HISTORY_FILE):
        return set()
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return set(_normalize(k) for k in data if k)
    except Exception as e:
        print(f"Error loading seen keywords: {e}")
    return set()

def save_seen_keywords(seen: Set[str]) -> None:
    """Persists seen keywords to JSON file."""
    os.makedirs(HISTORY_DIR, exist_ok=True)
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(sorted(list(seen)), f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Error saving seen keywords: {e}")

def mark_keywords_as_seen(keywords: List[str]) -> None:
    """Adds a list of keywords to seen history."""
    seen = load_seen_keywords()
    for kw in keywords:
        norm = _normalize(kw)
        if norm:
            seen.add(norm)
    save_seen_keywords(seen)

def is_keyword_seen(kw: str, seen_set: Set[str] = None) -> bool:
    """Checks whether a keyword has already been seen."""
    if seen_set is None:
        seen_set = load_seen_keywords()
    return _normalize(kw) in seen_set

def clear_seen_history() -> int:
    """Clears history so user can start fresh scan."""
    count = 0
    if os.path.exists(HISTORY_FILE):
        try:
            seen = load_seen_keywords()
            count = len(seen)
            os.remove(HISTORY_FILE)
        except Exception as e:
            print(f"Error clearing history: {e}")
    return count

def get_seen_count() -> int:
    """Returns total count of unique keywords discovered so far."""
    return len(load_seen_keywords())
