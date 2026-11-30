# ĐẶC TẢ KỸ THUẬT HỆ THỐNG: ASO KEYWORD SNIPER & OPPORTUNITY FINDER
**Hệ thống tự động phát hiện, phân tích và xếp hạng từ khóa ASO Google Play có tiềm năng Organic Installs cao**

---

## 1. TỔNG QUAN HỆ THỐNG (SYSTEM OVERVIEW)

### 1.1. Mục tiêu sản phẩm
Hệ thống được thiết kế để giải quyết bài toán cốt lõi của Indie Developer: **Tìm kiếm những từ khóa có nhu cầu tìm kiếm thực tế (Search Demand) nhưng mức độ cạnh tranh tiêu đề (Title Competition) gần như bằng 0**, cho phép nhà phát triển tạo app micro-utility hoặc clone chuyên biệt để lọt vào Top 1 - Top 3 tìm kiếm Google Play trong thời gian ngắn nhất.

### 1.2. Các chỉ số cốt lõi (Core Metrics)
1. **Title Exact Match Count ($N_{exact}$):** Số lượng ứng dụng trong Top 5 kết quả chứa chính xác từ khóa trong App Title.
2. **Search Volume Proxy ($S_v$):** Điểm ước lượng dung lượng tìm kiếm dựa trên vị trí đề xuất của Google Play Suggest và thứ hạng kết quả.
3. **Keyword Difficulty ($K_d$):** Độ khó từ khóa dựa trên sức mạnh của các app đối thủ hàng đầu (Review count, Install bucket, Developer Tier).
4. **Opportunity Score ($OS$):** Điểm cơ hội tổng hợp (0 - 100). Điểm càng cao, cơ hội leo Top 1-3 càng dễ.

---

## 2. KIẾN TRÚC HỆ THỐNG TỔNG THỂ (SYSTEM ARCHITECTURE)

```mermaid
flowchart TD
    subgraph Discovery_Engine ["1. Discovery Engine"]
        Seed[Seed Keywords] --> Soup[Alphabet Soup Expansion]
        Seed --> Affix[Intent/Modifier Expansion]
        Seed --> CatCrawl[Top Chart Niche Mining]
        Soup & Affix & CatCrawl --> SuggestAPI[Google Play Suggest Endpoint]
        SuggestAPI --> RawKeywords[(Raw Keyword Pool)]
    end

    subgraph Scraping_Pipeline ["2. SERP Scraping & Enrichment"]
        RawKeywords --> Queue[Job Queue / Rate Limiter]
        Queue --> PlayScraper[Google Play SERP Scraper]
        PlayScraper --> SERPData[Top 10 Apps Data per Keyword]
    end

    subgraph Scoring_Engine ["3. Opportunity Scoring Engine"]
        SERPData --> ExactMatch[Exact Match Analyzer]
        SERPData --> CompetitorMetrics[Competitor Strength Evaluator]
        ExactMatch & CompetitorMetrics --> FormulaEngine[Opportunity Score Calculator]
        FormulaEngine --> RankedDB[(PostgreSQL / SQLite)]
    end

    subgraph Presentation_Layer ["4. Dashboard & API"]
        RankedDB --> FastAPI[FastAPI Backend]
        FastAPI --> WebUI[Dashboard: Niche Screener & Explorer]
        WebUI --> Alert[Export / Niche Opportunity Alert]
    end
```

---

## 3. THUẬT TOÁN DISCOVERY (KEYWORD MINING ENGINE)

Hệ thống sử dụng 3 chiến lược kết hợp để đào bới toàn bộ không gian từ khóa từ Google Play Store:

### 3.1. Chiến lược 1: Alphabet Soup & Number Expansion
Đối với một từ khóa gốc $K_{seed}$ (ví dụ: `sạc`, `video`, `cleaner`, `pdf`), hệ thống tự động sinh các biến thể:
* **Hậu tố (Suffix):** `$K_{seed} + \text{ } + [a \dots z, 0 \dots 9]$` (Ví dụ: `snap video a`, `snap video b`...)
* **Tiền tố (Prefix):** `$[a \dots z] + \text{ } + K_{seed}$`
* **Infix (Chèn giữa):** Chèn khoảng trắng hoặc ký tự liên kết.

### 3.2. Chiến lược 2: Intent & Modifier Patterns
Ghép từ khóa gốc với các mẫu hành vi người dùng thường gõ trên Google Play:
* **Hành vi Download/Media:** `tải {seed}`, `tải {seed} không logo`, `download {seed} no watermark`, `{seed} saver`, `{seed} player`.
* **Hành vi Đo lường/Tiện ích:** `kiểm tra {seed}`, `đo {seed}`, `test {seed}`, `bật {seed}`, `tắt {seed}`, `{seed} master`, `{seed} pro`.
* **Hành vi Khắc phục/Tối ưu:** `tăng tốc {seed}`, `làm mát {seed}`, `dọn dẹp {seed}`, `khôi phục {seed}`.

### 3.3. Chiến lược 3: Reverse Engineering Top Charts (Khai thác ngách)
1. Cào Top 100 app Free trong các danh mục tiện ích: `TOOLS`, `VIDEO_PLAYERS`, `PRODUCTIVITY`, `LIBRARIES_AND_DEMO`.
2. Tách toàn bộ Title của các app này thành các cụm $2$-gram và $3$-gram (cặp 2 từ, 3 từ).
3. Loại bỏ stop words $\rightarrow$ Đẩy các cụm từ này làm **Seed Keywords** mới để quay lại Bước 3.1.

### 3.4. Giao thức truy vấn Google Suggest
Endpoint ngầm của Google Play (không cần token, phản hồi cực nhanh dạng JSON):
```http
GET https://suggestqueries.google.com/complete/search?client=play&hl={lang}&gl={country}&q={query}
```
* Phản hồi trả về danh sách mảng gợi ý: `["query", ["suggestion 1", "suggestion 2", ...], ...]`
* **Thứ tự xuất hiện ($Rank_{sug}$):** Gợi ý xuất hiện ở vị trí càng cao thì lượng người dùng tìm kiếm cụm đó càng lớn.

---

## 4. THUẬT TOÁN PHÂN TÍCH & CHẤM ĐIỂM CƠ HỘI (SCORING ENGINE)

Với mỗi từ khóa $K$, hệ thống thu thập Top 10 ứng dụng trong trang kết quả tìm kiếm (SERP) tại thị trường đích ($gl$, $hl$).

### 4.1. Title Match Classification (Phân loại độ trùng khớp Tiêu đề)
Hệ thống chuẩn hóa text (lowercase, remove punctuation, remove accents nếu cần so sánh linh hoạt):
* **Exact Match ($EM$):** Cụm từ khóa xuất hiện nguyên vẹn trong Title (ví dụ: Từ khóa `snap video` $\rightarrow$ Title: `Snap Video: Smart Download` $\Rightarrow EM = 1$).
* **Partial Match ($PM$):** Chứa tất cả các từ đơn trong từ khóa nhưng không liền mạch hoặc đảo thứ tự.
* **Semantic/No Match ($NM$):** Không chứa đầy đủ các từ trong Title (App lên top nhờ mô tả hoặc lượt tải).

Đếm trong Top 5 app:
* $N_{exact}$: Số lượng app trong Top 5 có $EM = 1$.
* $N_{partial}$: Số lượng app trong Top 5 có $PM = 1$.

### 4.2. Công thức tính Search Volume Proxy ($S_v$)
Google không công bố lượt tìm kiếm chính xác, do đó $S_v$ (thang điểm 1 - 100) được ước lượng qua hàm tổng hợp:

$$S_v = 0.5 \times V_{suggest} + 0.5 \times V_{serp\_installs}$$

Trong đó:
* $V_{suggest} = \max(0, 100 - (Rank_{sug} - 1) \times 10)$: Vị trí thứ 1 được 100 điểm, vị trí 10 được 10 điểm. Nếu từ khóa là kết quả của truy vấn ký tự ngắn (3-4 ký tự), $V_{suggest}$ được nhân hệ số $1.2$.
* $V_{serp\_installs} = \min\left(100, \log_{10}(\text{Median Installs của Top 3}) \times 15\right)$: Phản ánh quy mô lượng tải mà các app dẫn đầu đang nhận được.

### 4.3. Công thức tính Keyword Difficulty ($K_d$)
Độ khó thể hiện mức độ khó khăn để đánh bật các app hiện tại khỏi Top 5 (thang điểm 0 - 100):

$$K_d = (N_{exact} \times 25) + (N_{partial} \times 10) + W_{reviews} + W_{freshness}$$

Trong đó:
* **Trọng số Title Saturation:** Nếu cả 5 app đều có Exact Match ($N_{exact} = 5$), riêng chỉ số này đã là $125 \rightarrow K_d = 100$ (Bỏ qua ngay).
* **Trọng số Review ($W_{reviews}$):**
  $$W_{reviews} = \min\left(20, \frac{\text{Avg Reviews Top 5}}{10,000} \times 20\right)$$
* **Trọng số Cập nhật ($W_{freshness}$):**
  * Nếu trung bình ngày cập nhật cuối của Top 5 $> 180$ ngày: $W_{freshness} = 0$ (App cũ, dễ đánh bại).
  * Nếu $< 30$ ngày: $W_{freshness} = 15$ (Đối thủ đang tối ưu liên tục).

### 4.4. Công thức tính Opportunity Score ($OS$)
Điểm cơ hội $OS \in [0, 100]$:

$$OS = \begin{cases} 
0 & \text{nếu } N_{exact} \ge 3 \\
\min\left(100, \frac{S_v \times 1.5}{K_d + 15} \times 25\right) & \text{nếu } N_{exact} < 3
\end{cases}$$

#### Bảng phân tầng cơ hội (Actionable Tiers):
| Điểm $OS$ | Phân loại | Ý nghĩa & Hành động |
| :--- | :--- | :--- |
| **85 - 100** | 💎 **GOLDMINE** | $N_{exact} = 0$ hoặc $1$, $S_v > 50$. **Làm app ngay!** Đặt tên trúng từ khóa là gần như chắc chắn Top 1-3. |
| **70 - 84** | 🟢 **HIGH POTENTIAL** | Cạnh tranh thấp, volume tốt, các đối thủ top đầu có review thấp hoặc ít cập nhật. |
| **50 - 69** | 🟡 **MODERATE** | Cần đẩy thêm chút ASO về icon, screenshot và lượng cài đặt ban đầu để vượt top. |
| **< 50** | 🔴 **SKIP** | Đã bão hòa hoặc không đủ lượng tìm kiếm. |

---

## 5. THIẾT KẾ CƠ SỞ DỮ LIỆU (DATABASE SCHEMA)

Sử dụng **PostgreSQL** (hoặc **SQLite** cho phiên bản máy cá nhân/standalone).

```mermaid
erDiagram
    SEED_KEYWORD ||--o{ KEYWORD : generates
    KEYWORD ||--o{ SERP_SNAPSHOT : has_results
    APP ||--o{ SERP_SNAPSHOT : appears_in
    SCAN_JOB ||--o{ KEYWORD : discovers

    SEED_KEYWORD {
        int id PK
        string text
        string category
        string country
        string language
        boolean is_active
        datetime created_at
    }

    KEYWORD {
        int id PK
        int seed_id FK
        string keyword UK
        string country
        string language
        int suggest_rank
        float volume_score
        float difficulty_score
        float opportunity_score
        int exact_match_count
        string opportunity_tier
        datetime last_scanned_at
    }

    APP {
        string package_name PK
        string title
        string developer_name
        float score
        int ratings_count
        int min_installs
        string icon_url
        datetime last_updated
        datetime first_seen_at
    }

    SERP_SNAPSHOT {
        int id PK
        int keyword_id FK
        string package_name FK
        int rank_position
        boolean is_exact_match
        boolean is_partial_match
        datetime scanned_at
    }

    SCAN_JOB {
        int id PK
        string job_type
        string status
        int keywords_found
        datetime started_at
        datetime finished_at
    }
```

### Chi tiết DDL SQL:

```sql
-- Bảng lưu từ khóa hạt giống
CREATE TABLE seed_keywords (
    id SERIAL PRIMARY KEY,
    text VARCHAR(255) NOT NULL,
    category VARCHAR(100),
    country VARCHAR(10) DEFAULT 'vn',
    language VARCHAR(10) DEFAULT 'vi',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Bảng lưu toàn bộ từ khóa khai thác được kèm điểm số
CREATE TABLE keywords (
    id SERIAL PRIMARY KEY,
    seed_id INTEGER REFERENCES seed_keywords(id) ON DELETE SET NULL,
    keyword VARCHAR(255) NOT NULL,
    country VARCHAR(10) NOT NULL,
    language VARCHAR(10) NOT NULL,
    suggest_rank INTEGER DEFAULT 10,
    volume_score NUMERIC(5, 2) DEFAULT 0,
    difficulty_score NUMERIC(5, 2) DEFAULT 0,
    opportunity_score NUMERIC(5, 2) DEFAULT 0,
    exact_match_count INTEGER DEFAULT 0,
    opportunity_tier VARCHAR(20) DEFAULT 'SKIP',
    last_scanned_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_keyword_market UNIQUE (keyword, country, language)
);
CREATE INDEX idx_keywords_opp_score ON keywords (opportunity_score DESC);
CREATE INDEX idx_keywords_tier ON keywords (opportunity_tier);

-- Bảng cache thông tin ứng dụng
CREATE TABLE apps (
    package_name VARCHAR(255) PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    developer_name VARCHAR(255),
    score NUMERIC(3, 2),
    ratings_count INTEGER DEFAULT 0,
    min_installs BIGINT DEFAULT 0,
    icon_url TEXT,
    last_updated TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Bảng kết quả SERP từng thời điểm quét
CREATE TABLE serp_snapshots (
    id SERIAL PRIMARY KEY,
    keyword_id INTEGER REFERENCES keywords(id) ON DELETE CASCADE,
    package_name VARCHAR(255) REFERENCES apps(package_name) ON DELETE CASCADE,
    rank_position INTEGER NOT NULL,
    is_exact_match BOOLEAN DEFAULT FALSE,
    is_partial_match BOOLEAN DEFAULT FALSE,
    scanned_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_serp_keyword_id ON serp_snapshots (keyword_id);
```

---

## 6. THIẾT KẾ REST API (API SPECIFICATION)

Xây dựng bằng **FastAPI**:

### 6.1. Quản lý Quét & Hạt giống (Discovery & Job Engine)
* `POST /api/v1/seeds`
  * Body: `{"text": "sạc pin", "country": "vn", "language": "vi", "category": "TOOLS"}`
  * Chức năng: Thêm từ khóa hạt giống.
* `POST /api/v1/jobs/scan`
  * Body: `{"seed_ids": [1, 2], "depth": 1, "use_alphabet_soup": true}`
  * Chức năng: Kích hoạt background worker đào từ khóa và cào SERP.
* `GET /api/v1/jobs/{job_id}/status`
  * Chức năng: Theo dõi tiến độ quét (Số KW đã đào, số SERP đã cào, thời gian còn lại).

### 6.2. Tra cứu & Sàng lọc Từ khóa Cơ hội (Opportunities Screener)
* `GET /api/v1/keywords/opportunities`
  * Query params:
    * `tier`: `GOLDMINE` | `HIGH_POTENTIAL`
    * `min_volume`: Số nguyên (ví dụ: `40`)
    * `max_exact_match`: Số nguyên (ví dụ: `0` hoặc `1`)
    * `country`: `vn`, `us`...
    * `limit`: `50`, `offset`: `0`
  * Response: Danh sách từ khóa sắp xếp theo `opportunity_score DESC`, kèm thông tin Top 3 đối thủ hiện tại.
* `GET /api/v1/keywords/{keyword_id}/serp`
  * Response: Chi tiết 10 app trên SERP, phân tích vì sao từ khóa này được xếp hạng cao (Title gap, review thấp...).

---

## 7. ĐẶC TẢ GIAO DIỆN NGƯỜI DÙNG (DASHBOARD UI/UX)

Giao diện tập trung tối đa vào tính thực chiến ("Làm sao để dev nhìn vào là biết nên code app gì ngay").

```
+---------------------------------------------------------------------------------------------------+
|  ASO SNIPER DASHBOARD                  [Market: VN - Vietnamese v]  [+ Thêm Seed / Chạy Quét Mới] |
+---------------------------------------------------------------------------------------------------+
|  BỘ LỌC CƠ HỘI:                                                                                  |
|  [X] Chỉ hiện Kèo Thơm (Goldmine)   |  Min Volume: [ 50 ]  |  Max Exact Match in Title: [ 0 v ]   |
+---------------------------------------------------------------------------------------------------+
|  TỪ KHÓA               | VOLUME  | DIFFICULTY | TITLE EXACT | OPP SCORE | TOP 1 ĐỐI THỦ           |
+------------------------+---------+------------+-------------+-----------+-------------------------+
|  kiểm tra sạc nhanh    |   78    |     15     |   0 / 5     |   94 💎   | AccuBattery (No match)  |
|  snap video no logo    |   85    |     20     |   1 / 5     |   91 💎   | Video Downloader (Part) |
|  đo dòng điện sạc      |   62    |     10     |   0 / 5     |   88 💎   | Ampere Meter (No match) |
|  tải nhạc chuông remix |   70    |     25     |   1 / 5     |   82 🟢   | Nhạc Chuông Hay         |
+------------------------+---------+------------+-------------+-----------+-------------------------+
|  CHI TIẾT TỪ KHÓA ĐANG CHỌN: "kiểm tra sạc nhanh"                                                  |
|  - Gợi ý App Title tối ưu: "Kiểm Tra Sạc Nhanh - Đo Dòng Pin Ampere"                              |
|  - Phân tích Top 5: Cả 5 đối thủ đều không có cụm "kiểm tra sạc nhanh" trong tiêu đề.              |
|  - Khuyến nghị: Tạo 1 app micro-tool đo miliampere sạc, đặt exact title -> Cầm chắc Top 1.       |
+---------------------------------------------------------------------------------------------------+
```

---

## 8. CHIẾN LƯỢC RATE LIMIT & TRÁNH CAPTCHA

1. **Suggest Queries:** Google Suggest không giới hạn nghiêm ngặt IP. Có thể gửi 5 - 10 requests/giây một cách an toàn mà không bị block.
2. **SERP Scraping:** Dùng thư viện `google-play-scraper` (Python).
   * Giữ delay ngẫu nhiên (Jitter): `random.uniform(0.8, 2.0)` giây giữa các lần search.
   * Batching: Mỗi job quét 50 - 100 từ khóa rồi nghỉ 1-2 phút.
   * Xoay vòng User-Agent (Android Mobile UA vs Desktop UA).
   * Nếu quy mô lên hàng chục ngàn từ khóa/ngày: Cấu hình Proxy xoay (Residential Proxies hoặc Tor/Rotating HTTP proxies).

---

## 9. KẾ HOẠCH TRIỂN KHAI THEO GIAI ĐOẠN (ROADMAP)

* **Giai đoạn 1 (PoC Script - 1 ngày):** Viết script Python cào thử nghiệm 1 seed keyword $\rightarrow$ chạy Alphabet Soup $\rightarrow$ cào Top 5 SERP $\rightarrow$ tính điểm $OS$ và in ra terminal dạng bảng.
* **Giai đoạn 2 (Database & Backend Engine - 2 ngày):** Xây dựng SQLite/PostgreSQL schema, viết background job worker và FastAPI endpoints.
* **Giai đoạn 3 (UI Dashboard - 1-2 ngày):** Làm giao diện trực quan bằng Streamlit (nhanh nhất) hoặc React (Vite + Tailwind) để lọc và theo dõi từ khóa hàng ngày.
* **Giai đoạn 4 (Auto Alerts):** Thiết lập cronjob tự động quét mỗi sáng và bắn thông báo các từ khóa Goldmine mới phát hiện qua Telegram Bot.
