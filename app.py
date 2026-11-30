import os
import time
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Optional, List

from core.seeds import NICHE_CATEGORIES, SUPPORTED_MARKETS
from core.discovery import get_candidates_for_niche
from core.analyzer import analyze_keyword
from core.history import mark_keywords_as_seen, clear_seen_history, get_seen_count

app = FastAPI(title="ASO Keyword Sniper", description="Hệ thống tự động săn từ khóa Title Gap Google Play")

# HTML Template Path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_FILE = os.path.join(CURRENT_DIR, "templates", "index.html")
if not os.path.exists(TEMPLATE_FILE):
    TEMPLATE_FILE = os.path.join(os.getcwd(), "templates", "index.html")

class AutoDiscoverRequest(BaseModel):
    market: str = "global"
    niche: str = "all"
    seed: Optional[str] = None
    max_kws: int = 15

class AnalyzeSingleRequest(BaseModel):
    keyword: str
    market: str = "global"

@app.get("/", response_class=HTMLResponse)
async def serve_dashboard():
    """Serves the single-page application dashboard."""
    for p in [
        TEMPLATE_FILE,
        os.path.join(os.getcwd(), "public", "index.html"),
        os.path.join(os.getcwd(), "index.html"),
        os.path.join(CURRENT_DIR, "index.html"),
        os.path.join(CURRENT_DIR, "public", "index.html"),
        os.path.join(CURRENT_DIR, "templates", "index.html")
    ]:
        if p and os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                return f.read()
    return "<h1>Template not found!</h1>"

@app.get("/api/v1/meta")
async def get_metadata():
    """Returns supported markets and niche categories."""
    try:
        count = get_seen_count()
    except Exception:
        count = 0
    return {
        "markets": SUPPORTED_MARKETS,
        "niches": NICHE_CATEGORIES,
        "history_count": count
    }

@app.get("/api/v1/history-stats")
async def get_history_stats():
    """Returns the total number of unique keywords discovered so far."""
    try:
        count = get_seen_count()
    except Exception:
        count = 0
    return {
        "total_seen": count
    }

@app.post("/api/v1/clear-history")
async def clear_history():
    """Clears previously seen keywords so the user can start scanning from scratch."""
    cleared = clear_seen_history()
    return {
        "status": "success",
        "cleared_count": cleared,
        "message": f"Đã xóa lịch sử {cleared} từ khóa đã quét."
    }

@app.post("/api/v1/auto-discover")
async def auto_discover_keywords(req: AutoDiscoverRequest):
    """
    1-Click Auto Discovery Engine with Deduplication & Jackpot Detection:
    1. Selects unexhausted seeds dynamically.
    2. Mines suggestions from Google Play Suggest, excluding previously seen keywords.
    3. Scrapes Google Play Top 5 SERP for each fresh keyword.
    4. Evaluates Title Exact Match Gap, 5 Golden Signals, and Jackpot potential.
    5. Marks newly found keywords as 'seen'.
    """
    market = SUPPORTED_MARKETS.get(req.market, SUPPORTED_MARKETS["us"])
    lang = market["lang"]
    country = market["country"]

    # 1. Gather live suggestions (excluding previously seen if not explicit custom seed)
    candidates = get_candidates_for_niche(
        niche_key=req.niche,
        market_key=req.market,
        custom_seed=req.seed,
        max_candidates=req.max_kws,
        exclude_seen=True if not req.seed else False
    )

    if not candidates:
        msg = f"Không tìm thấy gợi ý tìm kiếm nào cho từ khóa '{req.seed}' trên Google Play!" if req.seed else "Đã quét hết các từ khóa gợi ý phổ biến cho ngách này! Bạn có thể ấn 'Xóa lịch sử đã quét' để quét lại hoặc chọn ngách khác."
        return {
            "status": "error",
            "message": msg,
            "data": [],
            "jackpot_pick": None
        }

    # 2. Analyze each candidate
    evaluated_keywords = []
    for cand in candidates:
        kw = cand["keyword"]
        rank = cand["suggest_rank"]
        
        analysis = analyze_keyword(
            keyword=kw,
            suggest_rank=rank,
            lang=lang,
            country=country
        )
        
        if analysis:
            evaluated_keywords.append(analysis)
            
        time.sleep(0.3)  # Respectful jitter

    # 3. Mark newly evaluated keywords as 'seen'
    if evaluated_keywords:
        mark_keywords_as_seen([item["keyword"] for item in evaluated_keywords])

    # 4. Sort: Jackpots first, then by Opportunity Score descending
    evaluated_keywords.sort(
        key=lambda x: (1 if x.get("is_jackpot") else 0, x["opportunity_score"]),
        reverse=True
    )

    # 5. Extract top jackpot pick
    jackpot_pick = next((item for item in evaluated_keywords if item.get("is_jackpot")), None)
    if not jackpot_pick and evaluated_keywords and evaluated_keywords[0]["opportunity_score"] >= 92:
        jackpot_pick = evaluated_keywords[0]

    return {
        "status": "success",
        "market": req.market,
        "niche": req.niche,
        "total_analyzed": len(evaluated_keywords),
        "total_seen_history": get_seen_count(),
        "jackpot_pick": jackpot_pick,
        "data": evaluated_keywords
    }

@app.post("/api/v1/analyze-single")
async def analyze_single_keyword(req: AnalyzeSingleRequest):
    """Analyzes a user-provided custom keyword against Google Play SERP."""
    kw = req.keyword.strip()
    if not kw:
        raise HTTPException(status_code=400, detail="Vui lòng nhập từ khóa hợp lệ.")

    market = SUPPORTED_MARKETS.get(req.market, SUPPORTED_MARKETS["us"])
    lang = market["lang"]
    country = market["country"]

    analysis = analyze_keyword(
        keyword=kw,
        suggest_rank=3,
        lang=lang,
        country=country
    )

    if not analysis:
        return {"status": "error", "message": f"Không thể lấy kết quả SERP cho '{kw}'.", "data": None}

    # Mark as seen
    mark_keywords_as_seen([analysis["keyword"]])

    return {
        "status": "success",
        "data": analysis
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
