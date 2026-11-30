# ASO KEYWORD SNIPER - TOOL SĂN TỪ KHÓA TOP 1 GOOGLE PLAY

Hệ thống tự động phát hiện các từ khóa "Kèo Thơm" (Title Gap) trên Google Play Store, ưu tiên thị trường quốc tế (US, UK, Global). Giúp nhà phát triển độc lập (Indie App Dev) chỉ cần ấn **1 nút "Gợi Ý"** là tìm ra các từ khóa có traffic organic lớn và app mới chỉ cần đặt tên chuẩn là có thể leo thẳng lên Top 1 - Top 2.

---

## 🚀 CÁCH KHỞI CHẠY (1-CLICK RUN)

### Cách 1: Chạy file Batch (Tiện nhất trên Windows)
* Nhấp đúp chuột vào file: `run_tool.bat`

### Cách 2: Chạy qua Terminal / PowerShell
```bash
python main.py
```
* Hệ thống sẽ tự động khởi động server nội bộ và mở trình duyệt tại: `http://127.0.0.1:8500`

---

## 🎯 CÁC TÍNH NĂNG CỐT LÕI

1. **Nút 1-Click: "⚡ GỢI Ý KÈO THƠM":**
   * Tự động quét các ngách tiện ích quốc tế: *Video Downloader, Sạc & Pin, Loa & Đẩy Nước, Mạng & Thiết Bị, Ảnh & PDF, Bảo Mật...*
   * Khai thác Google Suggest theo thời gian thực (chứng minh người dùng có gõ tìm kiếm thật).
   * Cào Top 5 đối thủ trên Google Play Store.
   * Lọc ra các từ khóa mà **Top 5 đối thủ chưa ai đặt tên chính xác (0 / 5 app)**.

2. **Chấm điểm Cơ Hội (Opportunity Score - OS):**
   * 💎 **KÈO THƠM (GOLDMINE):** $N_{exact} = 0$, điểm $OS \ge 85$. App mới chỉ cần đặt đúng tên là cầm chắc vé Top 1-2.
   * 🟢 **TIỀM NĂNG CAO:** $N_{exact} = 1$, điểm $OS \ge 70$. Chỉ có 1 đối thủ, dễ dàng vượt mặt vào Top 2-3.
   * 🔴 **BÃO HÒA:** Nhiều app đã tối ưu tên, độ cạnh tranh cao.

3. **Gợi Ý Tên App Chuẩn ASO (Dưới 30 ký tự):**
   * Tự động sinh tên app tối ưu kèm nút **Copy 1-Click** để bạn dùng đặt tên khi tạo app trên Google Play Console.
   * Đề xuất ý tưởng tính năng micro-app (làm nhanh trong 1-2 ngày).

4. **Xem Chi Tiết SERP Top 5 Đối Thủ:**
   * Xem trực quan tên, icon, developer, rating sao và số lượng review của 5 app đang đứng đầu.
   * Phân tích lý do vì sao app của bạn sẽ đánh bại đối thủ.

5. **Xuất Báo Cáo:**
   * Xuất danh sách từ khóa ra file CSV/Excel để lưu lại làm dần.
