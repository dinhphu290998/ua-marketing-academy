import urllib.request
import urllib.parse
import json
import time
import re
import random
from typing import List, Dict, Tuple, Set
from core.seeds import NICHE_CATEGORIES, INTENT_MODIFIERS, SUPPORTED_MARKETS
from core.history import load_seen_keywords, is_keyword_seen
from core.validator import validate_mobile_keyword

USER_AGENTS = [
    "Mozilla/5.0 (Linux; Android 14; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"
]

def clean_text(text: str) -> str:
    """Normalize text: lowercased, remove excessive spaces and special symbols."""
    text = text.lower()
    text = re.sub(r'[\r\n\t]+', ' ', text)
    text = re.sub(r'[^\w\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def fetch_suggestions(query: str, lang: str = "en", country: str = "us") -> List[Tuple[str, int]]:
    """
    Fetch live Google Play search suggestions.
    Returns list of tuples: [(suggested_keyword, rank_position), ...]
    """
    clean_q = clean_text(query)
    encoded = urllib.parse.quote(clean_q)
    
    url = f"https://suggestqueries.google.com/complete/search?client=android&hl={lang}&gl={country}&q={encoded}"
    
    headers = {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept": "*/*",
        "Accept-Language": f"{lang}-{country.upper()},{lang};q=0.9"
    }
    
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=4) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if len(data) > 1 and isinstance(data[1], list):
                results = []
                for idx, item in enumerate(data[1]):
                    kw = item[0] if isinstance(item, list) else item
                    kw = clean_text(str(kw))
                    if kw and len(kw) > 2:
                        results.append((kw, idx + 1))
                return results
    except Exception:
        try:
            fallback_url = f"https://suggestqueries.google.com/complete/search?client=chrome&hl={lang}&gl={country}&q={encoded}"
            req2 = urllib.request.Request(fallback_url, headers=headers)
            with urllib.request.urlopen(req2, timeout=4) as resp2:
                data2 = json.loads(resp2.read().decode("utf-8"))
                if len(data2) > 1 and isinstance(data2[1], list):
                    return [(clean_text(str(item)), idx + 1) for idx, item in enumerate(data2[1]) if len(str(item)) > 2]
        except Exception:
            pass
            
    return []

def get_candidates_for_niche(
    niche_key: str = "all",
    market_key: str = "us",
    custom_seed: Optional[str] = None,
    max_candidates: int = 15,
    exclude_seen: bool = True
) -> List[Dict]:
    """
    Extracts candidate keywords strictly for mobile apps.
    If custom_seed is given, strictly explores around this specific seed (e.g. 'app usage').
    Filters out desktop OS terms (Windows 10/11, PC, Laptop), piracy terms (APK, mod), and banned trademarks.
    """
    market = SUPPORTED_MARKETS.get(market_key, SUPPORTED_MARKETS["us"])
    lang = market["lang"]
    country = market["country"]
    
    seen_set: Set[str] = load_seen_keywords() if (exclude_seen and not custom_seed) else set()
    fresh_candidates = {}

    # Case 1: User specified a custom keyword/seed
    if custom_seed and custom_seed.strip():
        base_seed = clean_text(custom_seed.strip())
        is_val, _ = validate_mobile_keyword(base_seed)
        if is_val:
            fresh_candidates[base_seed] = 1

        # A. Direct suggestions for the user's custom seed
        suggs = fetch_suggestions(base_seed, lang=lang, country=country)
        for kw, rank in suggs:
            is_valid, _ = validate_mobile_keyword(kw)
            if is_valid and kw not in fresh_candidates:
                fresh_candidates[kw] = rank
                if len(fresh_candidates) >= max_candidates:
                    break

        # B. Expand with relevant intent & utility modifiers
        if len(fresh_candidates) < max_candidates:
            expanded_mods = [
                "tracker", "monitor", "timer", "limit", "history", "stats",
                "manager", "chart", "daily", "alert", "checker", "lock",
                "free", "pro", "easy", "widget", "android", "test", "tool"
            ]
            for mod in expanded_mods:
                if len(fresh_candidates) >= max_candidates:
                    break
                sub_suggs = fetch_suggestions(f"{base_seed} {mod}", lang=lang, country=country)
                for kw, rank in sub_suggs:
                    is_valid, _ = validate_mobile_keyword(kw)
                    if is_valid and kw not in fresh_candidates:
                        fresh_candidates[kw] = rank
                        if len(fresh_candidates) >= max_candidates:
                            break
                time.sleep(0.08)

        # C. Alphabet soup expansion for the custom seed
        if len(fresh_candidates) < max_candidates:
            letters = list("abcdefghijklmnopqrstuvwxyz")
            random.shuffle(letters)
            for ch in letters:
                if len(fresh_candidates) >= max_candidates:
                    break
                sub_suggs = fetch_suggestions(f"{base_seed} {ch}", lang=lang, country=country)
                for kw, rank in sub_suggs:
                    is_valid, _ = validate_mobile_keyword(kw)
                    if is_valid and kw not in fresh_candidates:
                        fresh_candidates[kw] = rank
                        if len(fresh_candidates) >= max_candidates:
                            break
                time.sleep(0.08)

        sorted_kws = sorted(fresh_candidates.items(), key=lambda x: x[1])
        return [{"keyword": kw, "suggest_rank": rank} for kw, rank in sorted_kws[:max_candidates]]

    # Case 2: Auto-discover across pre-curated niches
    seeds_pool = []
    if niche_key == "all":
        for cat_key, cat_data in NICHE_CATEGORIES.items():
            if cat_key != "all" and "seeds" in cat_data:
                seeds_pool.extend(cat_data["seeds"])
    else:
        cat_data = NICHE_CATEGORIES.get(niche_key, {})
        seeds_pool = list(cat_data.get("seeds", ["video downloader", "fast charging"]))
        
    random.shuffle(seeds_pool)
    
    letters = list("abcdefghijklmnopqrstuvwxyz")
    random.shuffle(letters)
    random_modifiers = random.sample(INTENT_MODIFIERS, min(6, len(INTENT_MODIFIERS)))
    
    for seed in seeds_pool:
        if len(fresh_candidates) >= max_candidates:
            break
            
        suggs = fetch_suggestions(seed, lang=lang, country=country)
        for kw, rank in suggs:
            is_valid, _ = validate_mobile_keyword(kw)
            if is_valid and kw not in fresh_candidates and not is_keyword_seen(kw, seen_set):
                fresh_candidates[kw] = rank
                if len(fresh_candidates) >= max_candidates:
                    break
                    
        time.sleep(0.1)
        
        if len(fresh_candidates) < max_candidates:
            sub_queries = [
                f"{seed} {random.choice(letters)}",
                f"{seed} {random.choice(random_modifiers)}"
            ]
            for sq in sub_queries:
                sub_suggs = fetch_suggestions(sq, lang=lang, country=country)
                for kw, rank in sub_suggs:
                    is_valid, _ = validate_mobile_keyword(kw)
                    if is_valid and kw not in fresh_candidates and not is_keyword_seen(kw, seen_set):
                        fresh_candidates[kw] = rank
                        if len(fresh_candidates) >= max_candidates:
                            break
                time.sleep(0.1)

    sorted_kws = sorted(fresh_candidates.items(), key=lambda x: x[1])
    return [{"keyword": kw, "suggest_rank": rank} for kw, rank in sorted_kws[:max_candidates]]
