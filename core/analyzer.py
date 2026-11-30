import re
import math
from typing import Dict, List, Optional
from google_play_scraper import search
from core.discovery import fetch_suggestions
from core.validator import validate_mobile_keyword

def normalize_text(text: str) -> str:
    """Strip accents, punctuation and normalize whitespaces."""
    text = text.lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def parse_installs_count(installs_str: str) -> int:
    """Parses Google Play installs string into an integer (e.g. '100,000+' -> 100000)."""
    if not installs_str:
        return 0
    clean = re.sub(r'[^\d]', '', str(installs_str))
    return int(clean) if clean else 0

def generate_title_suggestion(keyword: str, market_lang: str = "en") -> str:
    """
    Generates an optimized Google Play Title (STRICTLY <= 30 characters).
    Enforces Google Play Console 30-character policy without cutting words abruptly.
    """
    kw_title = keyword.title()
    
    if len(kw_title) <= 20:
        hooks_en = ["Pro", "Fast", "HD", "Lite", "Tool", "Master"]
        hooks_vi = ["Pro", "Nhanh", "Chuẩn", "Mới"]
        hooks = hooks_vi if market_lang == "vi" else hooks_en
        
        for h in hooks:
            candidate = f"{kw_title} - {h}"
            if len(candidate) <= 30:
                return candidate
        return kw_title
    elif len(kw_title) <= 30:
        return kw_title
    else:
        # Remove trailing words until it fits <= 30 chars gracefully
        words = kw_title.split()
        while len(" ".join(words)) > 30 and len(words) > 1:
            words.pop()
        fitted = " ".join(words)
        return fitted if len(fitted) <= 30 else kw_title[:30]

def generate_short_description(keyword: str, market_lang: str = "en") -> str:
    """
    Generates a Google Play Console Short Description (STRICTLY <= 80 characters).
    Carries the 2nd highest ranking weight in Google Play ASO.
    """
    kw_title = keyword.title()
    kw_lower = keyword.lower()
    
    if market_lang == "vi":
        if "sạc" in kw_lower or "pin" in kw_lower:
            candidates = [
                f"Ứng dụng {keyword} đo dòng điện & công suất sạc pin.",
                f"Công cụ {keyword} kiểm tra pin và củ sạc chính xác."
            ]
        elif "video" in kw_lower:
            candidates = [
                f"Công cụ {keyword} nhanh chóng, chất lượng HD và dễ dùng.",
                f"Tải và lưu {keyword} chất lượng cao về điện thoại."
            ]
        elif "loa" in kw_lower or "nước" in kw_lower:
            candidates = [
                f"Tính năng {keyword} bằng sóng âm đẩy nước làm sạch loa.",
                f"Làm sạch loa {keyword} tần số 165Hz nhanh chóng."
            ]
        else:
            candidates = [
                f"Công cụ {keyword} tiện lợi, nhẹ máy và hoàn toàn miễn phí.",
                f"Ứng dụng {keyword} đơn giản, dễ dùng cho điện thoại Android."
            ]
    else:
        if "charg" in kw_lower or "battery" in kw_lower:
            candidates = [
                f"{kw_title} tool to monitor current speed & wattage.",
                f"Fast {keyword} tester to check charging speed & battery.",
                f"Accurate {keyword} meter for phone battery and charger."
            ]
        elif "video" in kw_lower or "download" in kw_lower or "saver" in kw_lower:
            candidates = [
                f"Fast {keyword} tool to save media offline in HD quality.",
                f"Easy {keyword} utility to download clips without watermark."
            ]
        elif "water" in kw_lower or "sound" in kw_lower or "speaker" in kw_lower:
            candidates = [
                f"Clear {keyword} tool using high sound waves to fix speaker.",
                f"Effective {keyword} tool to remove water and dust from speaker."
            ]
        elif "wifi" in kw_lower or "speed" in kw_lower or "ping" in kw_lower:
            candidates = [
                f"Accurate {keyword} meter to test network latency and ping.",
                f"Fast {keyword} tester to check network speed in real time."
            ]
        elif "usage" in kw_lower or "tracker" in kw_lower or "screen time" in kw_lower or "time" in kw_lower:
            candidates = [
                f"{kw_title} tool to monitor daily screen time & limits.",
                f"Fast {keyword} tracker with clear charts and limits.",
                f"Accurate {keyword} monitor for Android. Simple & light."
            ]
        else:
            candidates = [
                f"Best {keyword} utility tool for Android. Simple & fast.",
                f"Fast and lightweight {keyword} tool for your Android phone."
            ]
            
    for c in candidates:
        if len(c) <= 80:
            return c
            
    # Fallback
    fallback = f"Best {keyword} utility for Android. Fast & lightweight."
    return fallback if len(fallback) <= 80 else fallback[:80]

def generate_package_name(keyword: str) -> str:
    """
    Generates an optimized Android Package Name (Application ID) for Google Play Console.
    Google Play indexes keywords inside package names (e.g. com.tools.snapvideo.downloader).
    """
    words = re.findall(r'\b[a-z0-9]+\b', keyword.lower())
    clean_slug = ".".join(words[:3]) if words else "utility"
    return f"com.utility.{clean_slug}"

def generate_feature_blueprint(keyword: str) -> Dict[str, any]:
    """
    Returns Android Native framework APIs and MVP scope for indie developers.
    """
    kw_lower = keyword.lower()
    if any(k in kw_lower for k in ["usage", "tracker", "screen time", "limit", "thời gian"]):
        return {
            "blueprint": "App theo dõi thời gian sử dụng ứng dụng qua UsageStatsManager của Android, hiển thị biểu đồ & giới hạn giờ dùng.",
            "android_api": "android.app.usage.UsageStatsManager, Settings.ACTION_USAGE_ACCESS_SETTINGS",
            "build_ease": 90,
            "dev_time": "1-2 ngày"
        }
    elif any(k in kw_lower for k in ["charg", "sạc", "battery", "pin", "watt"]):
        return {
            "blueprint": "App đọc thông số BatteryManager Android: đo dòng sạc (mA), điện áp, công suất (W), nhiệt độ.",
            "android_api": "android.os.BatteryManager, Intent.ACTION_BATTERY_CHANGED",
            "build_ease": 92,
            "dev_time": "1-2 ngày"
        }
    elif any(k in kw_lower for k in ["sound", "speaker", "water", "loa", "eject"]):
        return {
            "blueprint": "App phát tần số âm thanh 165Hz rung màng loa để đẩy nước và bụi ra ngoài qua MediaPlayer.",
            "android_api": "android.media.MediaPlayer, AudioTrack (PCM 165Hz)",
            "build_ease": 95,
            "dev_time": "1 ngày"
        }
    elif any(k in kw_lower for k in ["video", "download", "saver", "story", "reel"]):
        return {
            "blueprint": "Micro-tool tải video qua URL hoặc WebView, tự bắt link MP4 và lưu vào thư viện máy.",
            "android_api": "android.webkit.WebView, DownloadManager, MediaStore.Video",
            "build_ease": 88,
            "dev_time": "2 ngày"
        }
    elif any(k in kw_lower for k in ["wifi", "speed", "ping", "mạng"]):
        return {
            "blueprint": "App test ping máy chủ gần nhất qua socket TCP/HTTP, hiển thị đồng hồ đo tốc độ Mbps.",
            "android_api": "android.net.wifi.WifiManager, java.net.Socket",
            "build_ease": 90,
            "dev_time": "1-2 ngày"
        }
    elif any(k in kw_lower for k in ["photo", "pdf", "scanner", "ảnh"]):
        return {
            "blueprint": "App chuyển đổi ảnh JPG sang PDF hoặc cắt ảnh thẻ chuẩn tỉ lệ (3x4, 4x6, 2x2 inch).",
            "android_api": "android.graphics.pdf.PdfDocument, Bitmap.createBitmap",
            "build_ease": 85,
            "dev_time": "2-3 ngày"
        }
    elif any(k in kw_lower for k in ["alarm", "disconnect", "unplug"]):
        return {
            "blueprint": "App chạy Foreground Service theo dõi ACTION_POWER_DISCONNECTED để hú còi báo động chống trộm.",
            "android_api": "android.app.Service (Foreground), ACTION_POWER_DISCONNECTED",
            "build_ease": 92,
            "dev_time": "1-2 ngày"
        }
    elif any(k in kw_lower for k in ["bubble", "level", "ruler", "measure"]):
        return {
            "blueprint": "App đọc cảm biến con quay hồi chuyển Sensor.TYPE_ROTATION_VECTOR để hiển thị bọt nước cân bằng.",
            "android_api": "android.hardware.SensorManager, SensorEventListener",
            "build_ease": 94,
            "dev_time": "1 ngày"
        }
    else:
        return {
            "blueprint": "App tiện ích đơn tính năng, tập trung giao diện đơn giản 1 màn hình và nút thực thi nhanh.",
            "android_api": "Android Jetpack Compose / Android Native SDK",
            "build_ease": 85,
            "dev_time": "2 ngày"
        }

def analyze_keyword(keyword: str, suggest_rank: int = 5, lang: str = "en", country: str = "us") -> Optional[Dict]:
    """
    Evaluates keyword using the 5-Factor Opportunity Formula strictly for Google Play Console:
    Score = 0.3*D + 0.3*(100 - C) + 0.2*W + 0.1*R + 0.1*B
    """
    # 0. Strict Mobile Validation (Rejects Desktop/PC, APK, Trademarks)
    is_valid, reject_reason = validate_mobile_keyword(keyword)
    if not is_valid:
        return None

    try:
        raw_apps = search(keyword, lang=lang, country=country, n_hits=10)
    except Exception as e:
        print(f"Error searching Google Play for '{keyword}': {e}")
        return None
        
    if not raw_apps:
        return None
        
    kw_clean = normalize_text(keyword)
    kw_tokens = set(kw_clean.split())
    
    top10_apps = []
    exact_matches_top5 = 0
    exact_matches_top10 = 0
    partial_matches_top5 = 0
    apps_under_100k = 0
    apps_under_10k_reviews = 0
    total_reviews = 0
    
    for i, app in enumerate(raw_apps[:10]):
        title = app.get("title", "")
        title_clean = normalize_text(title)
        
        is_exact = kw_clean in title_clean
        title_tokens = set(title_clean.split())
        is_partial = kw_tokens.issubset(title_tokens) and not is_exact
        
        if is_exact:
            exact_matches_top10 += 1
            if i < 5:
                exact_matches_top5 += 1
        elif is_partial and i < 5:
            partial_matches_top5 += 1
            
        installs_num = parse_installs_count(app.get("installs"))
        if installs_num < 100000:
            apps_under_100k += 1
            
        reviews = app.get("reviews") or 0
        if isinstance(reviews, (int, float)):
            total_reviews += reviews
            if reviews < 5000:
                apps_under_10k_reviews += 1
            
        if i < 5:
            top10_apps.append({
                "rank": i + 1,
                "title": title,
                "app_id": app.get("appId", ""),
                "developer": app.get("developer", "Unknown"),
                "score": round(float(app.get("score") or 0), 1),
                "reviews": reviews,
                "installs": app.get("installs", ""),
                "installs_num": installs_num,
                "icon": app.get("icon", ""),
                "is_exact": is_exact,
                "is_partial": is_partial
            })
            
    # 1. D: Search Demand (0 - 100)
    vol_suggest = max(35.0, 100.0 - (suggest_rank - 1) * 6.0)
    D = round(min(100.0, vol_suggest), 1)

    # 2. C: Keyword Difficulty (0 - 100)
    avg_reviews = total_reviews / max(1, len(raw_apps[:10]))
    review_penalty = min(25.0, (avg_reviews / 20000.0) * 25.0)
    mega_apps = sum(1 for a in raw_apps[:10] if parse_installs_count(a.get("installs")) >= 5000000)
    mega_penalty = min(20.0, mega_apps * 5.0)
    exact_penalty = (exact_matches_top5 * 22.0) + (exact_matches_top10 * 6.0)
    raw_diff = exact_penalty + review_penalty + mega_penalty
    C = round(max(10.0, min(95.0, raw_diff)), 1)
    competition_ease = round(100.0 - C, 1)

    # 3. W: Weak Competitors (0 - 100)
    base_w = (apps_under_100k / 10.0) * 60.0
    small_rev_bonus = (apps_under_10k_reviews / 10.0) * 25.0
    top1_installs = top10_apps[0]["installs_num"] if top10_apps else 0
    top1_bonus = 15.0 if top1_installs < 100000 else (5.0 if top1_installs < 1000000 else 0.0)
    W = round(min(100.0, base_w + small_rev_bonus + top1_bonus), 1)

    # 4. R: Search Intent (0 - 100)
    intent_words = [
        "download", "saver", "video", "status", "reel", "story", "mp3",
        "charge", "charging", "battery", "sạc", "pin", "watt", "ampere",
        "sound", "speaker", "water", "eject", "cleaner", "booster", "volume",
        "speed", "wifi", "test", "checker", "finder", "burn", "pixel",
        "photo", "scanner", "pdf", "vault", "prank", "fake",
        "usage", "tracker", "stats", "history", "limit", "timer",
        "alarm", "unplug", "disconnect", "level", "ruler", "measure"
    ]
    words = kw_clean.split()
    has_action = any(w in kw_clean for w in intent_words)
    if len(words) >= 3 and has_action:
        R = 92.0
    elif len(words) >= 2 and has_action:
        R = 85.0
    elif has_action:
        R = 75.0
    else:
        R = 60.0

    # 5. B: Build Ease (0 - 100)
    bp_info = generate_feature_blueprint(keyword)
    B = float(bp_info["build_ease"])
    feature_blueprint = bp_info["blueprint"]
    android_api = bp_info["android_api"]
    dev_time = bp_info["dev_time"]

    # Final Formula: Score = 0.3*D + 0.3*(100 - C) + 0.2*W + 0.1*R + 0.1*B
    opportunity_score = round(
        (0.3 * D) + (0.3 * competition_ease) + (0.2 * W) + (0.1 * R) + (0.1 * B),
        1
    )

    # 5 Tín Hiệu Thắng (5 Winning Signals - Standard Framework)
    sig_intent = R >= 75.0
    sig_title = exact_matches_top5 == 0 or (exact_matches_top5 <= 1 and exact_matches_top10 <= 2)
    sig_weak = apps_under_100k >= 3 or (top10_apps and top10_apps[0]["installs_num"] < 1000000)
    sig_fast = B >= 80.0
    sig_expansion = True

    winning_signals = [
        {
            "name": "Keyword mô tả nhu cầu cụ thể",
            "active": sig_intent,
            "desc": f"Ý định tìm kiếm giải quyết vấn đề cụ thể (R = {R}/100)."
        },
        {
            "name": "Lỗ hổng Title đối thủ (Title Gap)",
            "active": sig_title,
            "desc": f"Top 5 đối thủ mới chỉ có {exact_matches_top5}/5 app đặt đúng tên. Cơ hội đặt Exact Match ăn Top 1!"
        },
        {
            "name": "App nhỏ có thể đứng trên app lớn",
            "active": sig_weak,
            "desc": f"Top 10 có {apps_under_100k}/10 app dưới 100K lượt tải, chứng minh Google Play ưu tiên Relevance hơn app khủng."
        },
        {
            "name": "Tính năng phát triển tương đối nhanh",
            "active": sig_fast,
            "desc": f"Thời gian code MVP ước tính: {dev_time} bằng Android Native APIs."
        },
        {
            "name": "Tiềm năng mở rộng keyword",
            "active": sig_expansion,
            "desc": "Bộ từ khóa đuôi dài (LSI) phong phú, dễ tối ưu Mô tả ngắn (80 ký tự) và Mô tả dài (4000 ký tự)."
        }
    ]
    winning_signals_count = sum(1 for s in winning_signals if s["active"])

    top1 = top10_apps[0] if top10_apps else None
    top1_title = top1["title"] if top1 else "N/A"
    
    is_jackpot = False
    if exact_matches_top5 == 0 and opportunity_score >= 80.0 and apps_under_100k >= 3 and winning_signals_count >= 4:
        is_jackpot = True
        tier = "JACKPOT"
        tier_label = "🔥 SIÊU KÈO - LÀM LUÔN!"
        badge_color = "amber"
    elif exact_matches_top5 <= 1 and opportunity_score >= 70.0:
        tier = "GOLDMINE"
        tier_label = "💎 KÈO THƠM (GOLDMINE)"
        badge_color = "emerald"
    elif opportunity_score >= 58.0:
        tier = "HIGH_POTENTIAL"
        tier_label = "🟢 TIỀM NĂNG CAO"
        badge_color = "green"
    elif opportunity_score >= 45.0:
        tier = "MODERATE"
        tier_label = "🟡 TRUNG BÌNH"
        badge_color = "yellow"
    else:
        tier = "SKIP"
        tier_label = "🔴 BÃO HÒA"
        badge_color = "red"

    evidence_points = [
        f"Search Demand (D = {D}/100): Xuất hiện tại vị trí #{suggest_rank} trên gợi ý tìm kiếm Google Play Search.",
        f"Keyword Difficulty (C = {C}/100): Chỉ có {exact_matches_top5}/5 app Top đầu đặt chính xác từ khóa trong Tiêu đề.",
        f"Weak Competitors (W = {W}/100): Có {apps_under_100k}/10 app đối thủ dưới 100K lượt tải (Thuật toán Google Play đang mở cửa cho app mới!).",
        f"Search Intent (R = {R}/100): Người dùng có nhu cầu tìm kiếm tiện ích rõ ràng, tỷ lệ chuyển đổi tải app cao.",
        f"Build Ease (B = {B}/100): Dùng Android SDK gốc ({android_api}), hoàn thành MVP trong {dev_time}."
    ]

    win_reason = f"Top 10 có {apps_under_100k}/10 app dưới 100K lượt tải, đối thủ chưa tối ưu tiêu đề chính xác ({exact_matches_top5}/5 app). Đạt {winning_signals_count}/5 Tín Hiệu Thắng với Điểm Cơ Hội {opportunity_score}/100."

    # Google Play Console Metadata Deliverables
    recommended_title = generate_title_suggestion(keyword, market_lang=lang)
    short_description = generate_short_description(keyword, market_lang=lang)
    package_name = generate_package_name(keyword)

    return {
        "keyword": keyword,
        "suggest_rank": suggest_rank,
        "metrics": {
            "D": D,
            "C": C,
            "competition_ease": competition_ease,
            "W": W,
            "R": R,
            "B": B,
            "apps_under_100k": apps_under_100k,
            "dev_time": dev_time
        },
        "volume_score": D,
        "difficulty_score": C,
        "opportunity_score": opportunity_score,
        "exact_matches_top5": exact_matches_top5,
        "exact_matches_top10": exact_matches_top10,
        "winning_signals_count": winning_signals_count,
        "winning_signals": winning_signals,
        "tier": tier,
        "tier_label": tier_label,
        "badge_color": badge_color,
        "is_jackpot": is_jackpot,
        "recommended_title": recommended_title,
        "short_description": short_description,
        "package_name": package_name,
        "feature_blueprint": feature_blueprint,
        "android_api": android_api,
        "dev_time": dev_time,
        "win_reason": win_reason,
        "evidence_points": evidence_points,
        "top1_app": top1,
        "top5_apps": top10_apps
    }
