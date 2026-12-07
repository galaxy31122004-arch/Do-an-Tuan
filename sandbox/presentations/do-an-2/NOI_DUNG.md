# Đồ án 2: Hệ thống giám sát nhiệt độ, độ ẩm dùng AT89S52, ESP32-C3 và IoT

- Phiên bản: **v2.0.0**, ngày 2026-12-07 (người dùng duyệt 2026-12-07)
- Bản nguồn: dàn ý `dan-y-v2.md` (10 slide, người dùng duyệt 2026-12-07) và báo cáo `versions/documents/bao-cao-do-an-2/v1.1.1/`
- Thay đổi so với v1.1.0: làm lại cả bộ theo skill `thuyet-trinh-pptx` (PPTX xanh dương, ít chữ, nhiều ảnh, kèm kịch bản chi tiết và lời nói). Thêm kết quả mạch thật; bỏ chi phí (báo cáo đã bỏ)
- Mẫu: `deck_kit`, nền trắng xanh dương, Times New Roman. Ít chữ, nhiều ảnh

## A. Nội dung hiển thị trên slide

### Slide 1: Mở đầu
- Trường Đại học Quy Nhơn · Khoa Kỹ thuật và Công nghệ, logo khoa
- **BÁO CÁO ĐỒ ÁN 2**
- **Thiết kế hệ thống giám sát nhiệt độ, độ ẩm sử dụng AT89S52, ESP32-C3 và nền tảng IoT**
- SV: Phạm Thanh Tuấn – 4651180064 · Nguyễn Quốc Sinh – 4651180021 · Lớp KTĐT-VT K46 · GVHD: TS. Nguyễn Đỗ Dũng
- Ảnh: mạch thật đã lắp (Hình 4.2)

### Slide 2: 1. Đặt vấn đề và mục tiêu
- Ba hạn chế của nhiệt ẩm kế tại chỗ: **Không xem từ xa · Không lưu lịch sử · Không cảnh báo**
- Bốn thẻ mục tiêu: **Đo và hiển thị** (DHT11 → OLED) · **Gửi lên Internet** (ESP32-C3 → ThingsBoard) · **Điều khiển** (relay 32 / 30 °C) · **Phần cứng** (KiCad, PCB 2 lớp)
- Ảnh: OLED đang hiển thị trên mạch thật (Hình 4.3)

### Slide 3: 2. Sơ đồ khối
- Hình: sơ đồ khối (Hình 2.1)
- **AT89S52:** đo · hiển thị · relay
- **ESP32-C3:** Wi-Fi · NTP · HTTPS
- **ThingsBoard:** lưu · dashboard · cảnh báo

### Slide 4: 3.1 Khối nguồn và AT89S52
- Chuỗi: **12 V** → **SR360** → **LM7805** → **+5V** → **3V3** (nhãn: Adapter, Chống ngược cực, Ổn áp, AT89S52 · relay LED, ESP32 · OLED)
- Hình: khối vi điều khiển AT89S52 (Hình 2.3)
- Bốn thẻ chân: **UART** P3.0, P3.1 · **I²C mềm** P0.3, P0.4 · **DHT11** P3.2 · **Relay** P1.0
- Dòng nhấn: Thạch anh 11,0592 MHz → baud 9600 chính xác

### Slide 5: 3.2 Chuyển mức TXS0108E và ESP32-C3
- Hình: khối TXS0108E và ESP32-C3 (Hình 2.8)
- Mốc: **A1/B1** P3.1 → GPIO3 · **A2/B2** GPIO4 → P3.0 · **A7, A8** I²C tới OLED · **OE** GPIO10, bật sau 100 ms
- Điểm nhấn: Chọn kênh theo vị trí trên PCB: dây ngắn, không bắt chéo

### Slide 6: 3.3 Khối relay cách ly quang
- Hình: khối relay (Hình 2.9)
- Thẻ số: **≈ 1,7 mA** dòng LED PC817 · **≈ 30 mA** cuộn relay 12 V · **32 / 30 °C** bật / tắt
- Điểm nhấn: P1.0 mức thấp → relay bật; reset hoặc lỗi cảm biến → relay tắt

### Slide 7: 3.4 Sơ đồ nguyên lý và mạch in
- Ba hình: sơ đồ nguyên lý (Hình 2.10) · mạch in 3D (Hình 2.11) · PCB thật chưa hàn (Hình 2.13)
- Bốn thẻ: **ERC** 0 lỗi · **DRC** 0 lỗi, 0 cảnh báo · **92,5 × 84,7 mm** · **2 lớp**, không via

### Slide 8: 4. Phần mềm
- Chuỗi: **DHT11** → **AT89S52** (hợp ngữ) → **UART** (CRC-8) → **ESP32-C3** → **HTTPS** → ảnh dashboard
- Thẻ: **4 loại khung:** M số đo · S trạng thái · T giờ · R lệnh relay
- Thẻ: **14 widget:** số đo, biểu đồ, CSV, cảnh báo, công tắc relay

### Slide 9: 5. Kết quả trên mạch thật (nền xanh đậm)
- Thẻ số: **HTTP 200** gửi lên ThingsBoard Cloud · **0 lỗi CRC** UART qua TXS0108E · **UTC+7** giờ NTP trên OLED · **4 lỗi** firmware đã sửa khi chạy thử
- Dòng cam: Chưa thử: nguồn 12 V · relay đóng cắt tải · mất mạng · cảnh báo Cloud
- Ảnh: dashboard dữ liệu thật 02/12/2026 (Hình 3.3), OLED báo SENSOR ERROR (Hình 4.4)

### Slide 10: 6. Kết luận và hướng phát triển
- **Đã làm được:** Mạch thật chạy đủ luồng đo → OLED → Cloud · Firmware hợp ngữ 8051 · Dashboard 14 widget
- **Hạn chế:** DHT11 sai số ±2 °C · Chưa lưu bù khi mất mạng · Chưa thử nguồn 12 V, relay
- **Hướng phát triển:** SHT31 / BME280 · Lưu bù dữ liệu · Chỉnh ngưỡng từ web · Nguồn xung
- Dải cuối: Em xin cảm ơn thầy cô và các bạn đã lắng nghe

## B. Ghi chú kiểm chứng (không đưa lên slide)

| Nội dung | Nguồn | Mức tin cậy |
|---|---|---|
| Chân AT89S52, kênh TXS0108E, OE GPIO10 | Báo cáo v1.1.1 Bảng 2.1, 2.2; `firmware/v0.5.0/esp32/include/settings.h` | Tốt (khớp code) |
| ≈ 1,2 W, ≈ 2,9 W LM7805; ≈ 1,7 mA; ≈ 30 mA | Báo cáo mục 2.3.2, 2.8 (tính từ dòng ước tính) | Ước tính, chưa đo |
| ERC 0 lỗi; DRC 0 lỗi, 0 cảnh báo; 92,5 × 84,7 mm | Báo cáo mục 2.9, 2.10; `docs/verification.md` | Tốt (kicad-cli) |
| HTTP 200, 0 lỗi CRC, giờ UTC+7, lệnh relay web | Báo cáo mục 4.4, Bảng 4.2; `documents/work-log.md` 01–04/12/2026 | Tốt (log Serial, ảnh) |
| 4 lỗi firmware đã sửa | Báo cáo mục 4.4; `docs/verification.md` | Tốt |
| 14 widget | `dashboard/environment-monitor.json` (đếm 14) | Tốt |
| DHT11 0–50 °C ±2 °C, 20–90 % ±5 % | Báo cáo mục 1.4 (datasheet [3]) | Tốt |

Điểm cần lưu ý:
- Khung M thiết kế 2 s, đo thực tế khoảng 3–4 s; slide không ghi chu kỳ, kịch bản ghi cả hai.
- Mạch chạy bằng nguồn USB của ESP32-C3; relay đang lắp là SRD-05VDC (thiết kế SRD-12VDC). Slide 9 và 10 nói rõ phần chưa thử.

Nguồn ảnh: toàn bộ là hình trong báo cáo đồ án (`documents/bao-cao-do-an-2/figures/`) và ảnh nhóm chụp mạch thật (`documents/sources/lap-mach/`).
