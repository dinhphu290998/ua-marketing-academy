"""
High-Potential Clean Niche Seed Library for Android Mobile Apps.
Strictly mobile-focused utilities. Zero PC/desktop terms, zero trademarks.
"""

NICHE_CATEGORIES = {
    "all": {
        "name": "Tất Cả Các Ngách (All Niches)",
        "icon": "🌟",
        "description": "Quét luân phiên ngẫu nhiên toàn bộ các ngách tiện ích quốc tế, không trùng lặp."
    },
    "video_media": {
        "name": "Video & Media Tools",
        "icon": "🎬",
        "description": "Tải video đa nền tảng, lưu status, lưu story, tách nhạc MP3, nén video không logo.",
        "seeds": [
            "snap video", "status saver", "story saver", "reel download",
            "video saver without watermark", "short video download", "media grabber",
            "video to mp3", "audio extractor", "video converter mp4",
            "video compressor reduce size", "slow motion video maker",
            "video reverse rewind", "status video saver", "reel saver hd",
            "tube downloader hd", "video cut and join", "subtitle downloader",
            "video format converter", "play video offline"
        ]
    },
    "battery_charging": {
        "name": "Pin, Sạc & Phần Cứng Điện Thoại",
        "icon": "⚡",
        "description": "Đo dòng sạc điện thoại, kiểm tra sạc nhanh, kiểm tra sức khỏe pin, cảnh báo sạc đầy.",
        "seeds": [
            "fast charging test", "charging speed meter", "charger wattage test",
            "battery health test", "charging sound alert", "ampere charging",
            "battery cycle count", "fast charge check", "battery monitor widget",
            "charging animation 3d", "charger disconnect alarm", "battery full alarm",
            "cpu temperature cooler", "battery saver ultra", "overheating alert phone",
            "battery life extender", "charge current tester"
        ]
    },
    "sound_speaker": {
        "name": "Loa & Âm Thanh (Water Eject)",
        "icon": "🔊",
        "description": "Đẩy nước đẩy bụi loa điện thoại qua sóng âm, tăng âm lượng, khuếch đại micro, đổi giọng.",
        "seeds": [
            "speaker cleaner water", "water eject sound", "volume booster max",
            "speaker dust remover", "sound amplifier", "bass booster equalizer",
            "water out of speaker", "hearing amplifier", "microphone live mic",
            "voice changer girl", "decibel sound meter", "noise generator white noise",
            "ear speaker volume booster", "water eject shortcut", "fix my speakers clear wave",
            "high frequency sound generator", "headphones volume booster"
        ]
    },
    "network_device": {
        "name": "Mạng & Tiện Ích Thiết Bị",
        "icon": "📶",
        "description": "Đo tốc độ wifi, tìm tai nghe bluetooth, sửa điểm chết màn hình, test cảm ứng.",
        "seeds": [
            "wifi speed test", "bluetooth finder", "airpod tracker",
            "screen burn in fix", "dead pixel test", "wifi signal meter",
            "ping test gamer", "touch screen test", "wifi password show qr",
            "dns changer fast", "display hz test", "vibration tester motor",
            "compass accurate sensor", "hotspot data tracker", "bluetooth device locator"
        ]
    },
    "photo_document": {
        "name": "Ảnh, Camera & Tài Liệu",
        "icon": "📷",
        "description": "Chụp ảnh thẻ, đóng dấu ngày giờ camera, nén video, quét tài liệu sang PDF.",
        "seeds": [
            "passport photo maker", "id photo background", "timestamp camera date",
            "compress video size", "photo to pdf converter", "receipt scanner pdf",
            "blur background photo", "watermark remover video", "compress photo kb",
            "background eraser transparent", "pdf merge combine", "id card maker print",
            "magnifying glass zoom", "document camera scanner", "image resize 50kb"
        ]
    },
    "security_utility": {
        "name": "Bảo Mật & Tiện Ích Tiện Lợi",
        "icon": "🔒",
        "description": "Khóa máy tính ngụy trang, cuộc gọi giả khẩn cấp, chuông chống trộm nhấc máy.",
        "seeds": [
            "secret calculator vault", "fake call prank", "anti theft alarm phone",
            "hidden photo vault", "fake battery percentage", "app lock fingerprint",
            "screen recorder no lag", "dont touch my phone alarm", "counter clicker tally",
            "flashlight strobe blink", "whistle phone finder", "clap to find phone"
        ]
    },
    "sensors_daily_tools": {
        "name": "Cảm Ứng & Thước Đo Hàng Ngày",
        "icon": "📐",
        "description": "Thước đo cm, bọt nước cân bằng, máy đo kim loại, máy đếm bước chân.",
        "seeds": [
            "bubble level tool", "ruler measure cm", "metal detector gold",
            "sound meter db", "pedometer step tracker", "lux light meter",
            "barometer altitude meter", "stud finder wall", "speedometer gps kph",
            "protractor angle finder", "magnometer sensor"
        ]
    }
}

INTENT_MODIFIERS = [
    "download", "free", "no watermark", "fast", "pro", "test",
    "checker", "hd", "easy", "sound", "app", "without watermark",
    "offline", "lite", "saver", "meter", "tool"
]

SUPPORTED_MARKETS = {
    "global": {"name": "🌐 Toàn Cầu (Global English)", "lang": "en", "country": "us"},
    "us": {"name": "🇺🇸 United States (Mỹ - Tiếng Anh)", "lang": "en", "country": "us"},
    "gb": {"name": "🇬🇧 United Kingdom (Anh)", "lang": "en", "country": "gb"},
    "vn": {"name": "🇻🇳 Việt Nam (Tiếng Việt)", "lang": "vi", "country": "vn"},
    "in": {"name": "🇮🇳 India (Ấn Độ - Tiếng Anh)", "lang": "en", "country": "in"},
    "br": {"name": "🇧🇷 Brazil (Bồ Đào Nha)", "lang": "pt", "country": "br"}
}
