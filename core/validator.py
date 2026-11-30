"""
Mobile App Keyword Validator & Negative Filter.
Strictly filters out:
1. Desktop/PC/OS terms (windows, laptop, pc, mac, ios, powerpoint, etc.)
2. Piracy/Web APK terms (apk, mod, hack, crack, obb, etc.)
3. Dangerous Trademark terms that will get an indie app banned/suspended by Google Play
4. Non-mobile intents.
"""

import re
from typing import Tuple

# Blacklist of Desktop, PC, Software and non-Android platforms
PLATFORM_BLACKLIST = [
    "windows", "windows 10", "windows 11", "win 10", "win 11", "win 7", "win xp",
    "laptop", "pc", "computer", "mac", "macos", "macbook", "imac",
    "ios", "iphone", "ipad", "apple watch", "chromebook", "linux", "ubuntu",
    "powerpoint", "word doc", "excel sheet", "photoshop", "illustrator",
    "extension", "chrome extension", "firefox addon",
    "emulator", "bluestacks", "nox", "ldplayer", "memu",
    "ps4", "ps5", "xbox", "switch", "nintendo",
    "driver", "usb driver", "motherboard", "bios"
]

# Blacklist of Piracy, Web-sideload, Clone Violations and Suffix garbage
PIRACY_GARBAGE_BLACKLIST = [
    "apk", "mod", "hack", "cheat", "crack", "unlimited money",
    "obb", "mediafire", "mega nz", "torrent", "download pc",
    "keygen", "free download pc", "exe", "zip", "rar",
    "clone", "cloner", "cloning"
]

# Dangerous Trademarks (Google Play will SUSPEND your app for Impersonation if put in Title)
TRADEMARK_BLACKLIST = [
    "parallel space", "whatsapp", "tiktok", "instagram", "youtube",
    "facebook", "telegram", "netflix", "spotify", "snapchat", "reddit", "twitter",
    "capcut", "kinemaster", "tubemate", "snaptube", "vidmate", "inshot",
    "picsart", "snapseed", "canva", "filmora", "alight motion", "vsco",
    "truecaller", "shazam", "clean master", "ccleaner", "duolingo"
]

def validate_mobile_keyword(keyword: str) -> Tuple[bool, str]:
    """
    Validates if a keyword is genuine, safe, and viable for a Google Play Mobile App.
    Returns: (is_valid: bool, rejection_reason: str)
    """
    kw_lower = keyword.lower().strip()
    words = set(re.findall(r'\b\w+\b', kw_lower))
    
    # 1. Check Platform & Software Blacklist
    for term in PLATFORM_BLACKLIST:
        if term in kw_lower:
            return False, f"Chứa thuật ngữ máy tính/phần mềm bàn ({term}), không phải ứng dụng mobile!"
            
    # 2. Check Piracy/APK Suffix
    for term in PIRACY_GARBAGE_BLACKLIST:
        if term in words or f" {term}" in kw_lower or f"{term} " in kw_lower:
            return False, f"Chứa từ khóa web/tải lậu ({term}), không được dùng trong tên app Google Play!"

    # 3. Check Dangerous Trademarks
    for tm in TRADEMARK_BLACKLIST:
        if tm in kw_lower:
            return False, f"Chứa thương hiệu độc quyền ({tm}) có nguy cơ bị Google Play khóa app vì bản quyền/mạo danh!"

    # 4. Keyword length & structure check
    if len(words) < 2 and kw_lower not in ["ampere", "fast charging", "water eject"]:
        return False, "Từ khóa quá ngắn hoặc quá chung chung."
        
    if len(kw_lower) > 32:
        return False, "Từ khóa quá dài, vượt quá giới hạn ký tự của App Title Google Play."

    return True, "Hợp lệ cho ứng dụng mobile"
