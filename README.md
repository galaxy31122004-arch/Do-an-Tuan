# Đồ án 2 — Giám sát nhiệt độ và độ ẩm qua Internet

Thiết kế đã thống nhất: **DHT11 → AT89S52 → OLED SSD1315**; **AT89S52 ↔ ESP32 → Wi-Fi/Internet → nền tảng IoT → dashboard web**.

- Mạch thật; AT89S52 phụ trách đo/hiển thị, ESP32 phụ trách mạng.
- OLED trắng 0,96 inch I²C, hai trang qua nút nhấn.
- Nền tảng có sẵn theo hướng ThingsBoard; dịch vụ cụ thể chưa chốt.
- Dashboard: số đo mới nhất, biểu đồ, lịch sử, lọc thời gian, CSV và cảnh báo ngưỡng.
- Mất mạng vẫn đo tại chỗ; tự kết nối lại, chưa lưu bù.
- Relay: AT89S52 tự bật tải ≥ 32,0 °C, tắt ≤ 30,0 °C, tắt khi lỗi cảm biến; từ v0.3.0 có thể bật/tắt từ dashboard (Manual control + Relay switch), mất liên lạc ESP32 thì về tự động. Trạng thái hiện trên OLED (`WEB` khi web đang điều khiển) và dashboard.
- Firmware hiện tại: **v0.4.4** (bảng phiên bản ở [firmware/README.md](firmware/README.md)).

## Tài liệu

- Bản gốc: [Tóm tắt đề tài](documents/sources/de-tai/TÓM%20TẮT%20ĐỀ%20TÀI%20ĐỒ%20ÁN%202.docx).
- Bản cập nhật: [Tóm tắt IoT OLED](documents/sources/de-tai/TÓM%20TẮT%20ĐỀ%20TÀI%20ĐỒ%20ÁN%202%20-%20IoT%20OLED.docx).
- [Cấu trúc tài liệu](documents/de-tai/01-cau-truc-tong-the.md) và [phạm vi đã xác nhận](documents/de-tai/02-yeu-cau-thong-tin.md).

## Workspace

AXON lưu trạng thái tại `.planning/state.json`; bối cảnh, kiến trúc và quy ước tại `.planning/project/`. Planning có repository riêng và lịch sử tự lưu cục bộ. Chưa cấu hình remote.

## Firmware, dashboard và phần cứng

| Thành phần | Tệp / hướng dẫn |
|---|---|
| AT89S52 — đọc DHT11, giờ từ ESP32, OLED, UART, relay | [main.c](firmware/v0.4.4/at89s52/main.c) |
| ESP32 — UART, Wi-Fi, HTTPS, NTP, lệnh relay từ web | [main.cpp](firmware/v0.4.4/esp32/src/main.cpp) |
| Build, nạp và giao thức | [Hướng dẫn firmware](docs/firmware.md) |
| Dashboard native để import | [environment-monitor.json](dashboard/environment-monitor.json) |
| Tạo thiết bị, dashboard và alarm rules | [Hướng dẫn nền tảng](dashboard/README.md) |
| Tất cả linh kiện cần lắp/hàn | [BOM.md](hardware/BOM.md) / [BOM.csv](hardware/BOM.csv) |
| Sơ đồ nối dây | [Hình SVG](hardware/wiring.svg) / [Bảng chân chi tiết](hardware/wiring.md) |
| Kế hoạch và nguồn kỹ thuật | [Kế hoạch](docs/implementation-plan.md) / [Nguồn](docs/sources.md) |
| Giá linh kiện và PCB 120.000đ | [Bảng giá](hardware/cost-estimate.md) / [CSV](hardware/cost-estimate.csv) |
| ThingsBoard thật trên máy | [Local demo](dashboard/local/README.md) — http://127.0.0.1:18080 |

## Chạy thử

1. Lắp và kiểm tra nguồn theo tài liệu phần cứng; chưa có PCB sản xuất tự động từ sơ đồ này.
2. Nạp AT89S52 bằng Burn-E với HEX được biên dịch từ đúng mã nguồn, chạy Verify rồi cắm AT89S52 vào mạch. File HEX đã build: `firmware/v0.4.4/at89s52/release/environment-monitor.hex`; kiểm tra bộ đệm Burn-E trước khi nạp (xem [Hướng dẫn firmware](docs/firmware.md)). Build ESP32 bằng `pio run -d firmware/v0.4.4/esp32 -e esp32c3`.
3. Tạo `firmware/v0.4.4/esp32/include/secrets.h` từ file example; điền HTTPS host, device token và root CA. Mạng Wi-Fi nằm trong `wifi_secrets.h` do script sinh ra, hoặc nhập qua trang cấu hình `ESP32-Setup-XXXX`. Không đưa credentials lên Git.
4. Tạo device `ENV-MONITOR-01`, import dashboard và cấu hình alarm rules theo hướng dẫn nền tảng.
5. Có thể dùng environment `demo` để phát dữ liệu giả có nhãn trước khi gắn AT89S52.

## Trạng thái kiểm tra

- **Mạch thật đã chạy (2026-12-01/02):** DHT11 → AT89S52 → OLED hiển thị nhiệt độ, độ ẩm, giờ; ESP32-C3 gửi lên ThingsBoard Cloud qua HTTPS (HTTP 200 khoảng mỗi 3–4 s, `UART errors=0`); dashboard có dữ liệu thật. Chi tiết: [docs/verification.md](docs/verification.md) và `documents/work-log.md`.
- Không dùng RTC/pin dự phòng. ESP32 lấy giờ NTP, gửi cho AT89S52 hiển thị UTC+7; khởi động chưa có mạng báo chưa đồng bộ.
- TXS0108E: bốn kênh I²C/UART, OE từ GPIO10.
- **Chưa kiểm tra:** relay đóng cắt thật (board đang lắp relay SRD-05VDC trong khi thiết kế cấp cuộn từ +12V, cần thay SRD-12VDC trước khi cấp 12 V), alarm rules trên ThingsBoard Cloud, chạy dài, độ chính xác cảm biến.
- Bản demo ThingsBoard CE cục bộ (`http://127.0.0.1:18080`) vẫn dùng dữ liệu giả lập có nhãn; xem [cách chạy/dừng demo](dashboard/local/README.md).
