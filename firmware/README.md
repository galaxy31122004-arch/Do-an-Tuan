# Firmware theo phiên bản

Mỗi phiên bản là một bản sao đầy đủ. Chỉ sửa thư mục mới nhất; thư mục cũ đóng băng.

| Thư mục | Phiên bản | Nội dung | Build |
|---|---|---|---|
| [v0.4.3](v0.4.3/) | 0.4.3 (chưa phát hành, đang sửa) | ESP32 Wi-Fi: lần quét đầu không thấy mạng thì quét lại tối đa 3 lần và thử thẳng mạng kết nối được lần trước; khi đang mở portal, thử lại mạng đã biết mỗi 30 s (trước 5 phút). Module lấy từ skill `esp32-wifi-provisioning`. AT89S52 giữ nguyên như v0.4.2 | AT89S52: `firmware/v0.4.3/at89s52/build.ps1`; ESP32: `pio run -d firmware/v0.4.3/esp32 -e esp32c3` |
| [v0.4.2](v0.4.2/) | 0.4.2 (đóng băng; đã chạy trên mạch thật 2026-12-02) | OLED nhanh hơn: bỏ `delay_us(5)` trong từng bit I2C (mỗi lần gọi tốn khoảng 25 µs trên 8051), chỉ giữ vài NOP quanh START/STOP; chỉ vẽ lại các dòng thay đổi, dòng tiêu đề, dòng trống và chân trang chỉ vẽ khi khởi tạo hoặc đổi trang. ESP32 giữ nguyên như v0.4.0 | AT89S52: `firmware/v0.4.2/at89s52/build.ps1`; ESP32: `pio run -d firmware/v0.4.2/esp32 -e esp32c3` |
| [v0.4.1](v0.4.1/) | 0.4.1 (đóng băng, đã chạy trên mạch thật 2026-12-02: khung khoảng 3 s) | Sửa lỗi v0.4.0: AT89S52 tính lịch ở mỗi vòng 10 ms làm khung M chậm còn khoảng 40 s một lần; giờ chỉ vẽ lại dòng giờ khi có khung T mới (khoảng 1 lần/giây). ESP32 giữ nguyên như v0.4.0 | AT89S52: `firmware/v0.4.1/at89s52/build.ps1`; ESP32: `pio run -d firmware/v0.4.1/esp32 -e esp32c3` |
| [v0.4.0](v0.4.0/) | 0.4.0 (đóng băng, đã nạp lên mạch 2026-12-02; AT89S52 có lỗi vòng lặp chậm) | Giảm độ trễ: AT89S52 áp lệnh relay (web/tự động) ngay mỗi vòng 10 ms thay vì mỗi lần đọc DHT11 (~3 s), dòng giờ OLED cập nhật mỗi giây; ESP32 gửi mỗi khung mới (~3 s, trước 10 s) và giữ lại số đo nhảy > 5 °C / 15 %RH cho tới khi lần đo sau xác nhận | AT89S52: `firmware/v0.4.0/at89s52/build.ps1`; ESP32: `pio run -d firmware/v0.4.0/esp32 -e esp32c3` |
| [v0.3.0](v0.3.0/) | 0.3.0 (đóng băng, đã chạy trên mạch thật 2026-12-02) | Điều khiển relay từ ThingsBoard: shared attribute `relay_manual`, `relay_on`; frame `$R,mode` (0 auto, 1 tắt, 2 bật); cờ bit 3 trong frame M; telemetry `relay_manual`; OLED thêm `WEB`; mất liên lạc thì về tự động | AT89S52: `firmware/v0.3.0/at89s52/build.ps1`; ESP32: `pio run -d firmware/v0.3.0/esp32 -e esp32c3` |
| [v0.2.0](v0.2.0/) | 0.2.0 (đóng băng, đã chạy trên mạch thật 2026-12-01) | Thêm relay P1.0 chân 1 (J6): tự bật ≥ 32,0 °C, tắt ≤ 30,0 °C, tắt khi lỗi cảm biến; cờ bit 2 trong frame M; OLED dòng RELAY; ESP32 gửi `relay` | AT89S52: `firmware/v0.2.0/at89s52/build.ps1`; ESP32: `pio run -d firmware/v0.2.0/esp32 -e esp32c3` |
| [v0.1.0](v0.1.0/) | 0.1.0 (đóng băng) | `at89s52/` (SDCC, HEX ở `release/`), `esp32/` (PlatformIO, ESP32-C3), `common/` (giao thức UART, đồng hồ) | AT89S52: `firmware/v0.1.0/at89s52/build.ps1`; ESP32: `pio run -d firmware/v0.1.0/esp32 -e esp32c3` |

Phiên bản mới: chép `v0.1.0/` sang `v<mới>/`, cập nhật đường dẫn trong README, docs, tests, `.gitignore` và `.gitattributes`, rồi ghi thêm dòng vào bảng này.
