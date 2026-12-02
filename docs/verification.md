# Kiểm tra bản triển khai — 2026-11-01

## Đã chạy trên máy phát triển

- PlatformIO `esp32c3`, đích C3 SuperMini với UART1/USB CDC: build thành công; RAM 40.188/327.680 byte, Flash 912.622/1.310.720 byte.
- PlatformIO `demo`, đích C3: build thành công; RAM 40.196/327.680 byte, Flash 912.768/1.310.720 byte.
- Native C `tests/test_protocol.c`: qua CRC-8/SMBUS, frame lỗi/checksum lỗi/đảo chữ số, overflow, flags, ngày nhuận/calendar; mirror thời gian chưa đồng bộ, hợp lệ, hết hạn và xóa khi T=0.
- `tests/check_artifacts.py`: 11 widget có alias đúng; các khóa telemetry/ngưỡng đầy đủ; BOM 38 reference không trùng trong 27 dòng, đã bỏ RTC ngoài và dùng TXS0108E.
- `hardware/wiring.svg`: XML hợp lệ. File Intel HEX có checksum đúng, địa chỉ trong 8 KB, EOF hợp lệ và khớp hash nguồn/release; đây là kiểm tra file, không phải Burn-E Verify chip.
- Review độc lập: đã sửa race khởi đầu phản hồi DHT11; đổi XOR thành CRC-8 để phát hiện lỗi đổi vị trí byte tốt hơn. Đã build/test lại sau khi sửa.
- ThingsBoard CE 4.3.1.8 + PostgreSQL 18 chạy thật trong Docker cục bộ. Dashboard import thành công, có dữ liệu mô phỏng được đánh dấu rõ; UI toàn tiếng Anh.
- Playwright trên Edge: biểu đồ đúng °C/%RH, không có page error; lưu ngưỡng high temperature=29 thành công qua UI, kiểm tra API rồi khôi phục 28. Native alarm history có bản ghi từ profile/rule chain riêng.
- Bảng giá bao phủ đủ 38 reference: các mục đã có giá + PCB120.000đ = 403.500đ; F1 chưa có giá đúng quy cách và chưa được cộng. Không biến giá giữ chỗ thành giá mua thực tế.

- AT89S52: SDCC mcs51 small, 11,0592 MHz/12T, Flash 7.276/8.192 byte, không dùng RAM ngoài; vùng stack ban đầu 52 byte. HEX và hash nguồn tại `firmware/v0.2.0/at89s52/release/`.
- uCsim C52: chạy 2.000.000 lệnh, xuất các frame đo lỗi cảm biến có CRC đúng; CPU vẫn chạy. Tiêm frame S/T hoàn chỉnh vào bộ đệm, ép hai trang OLED với ACK giả trong bộ nhớ mô phỏng: stack cao nhất 0xF0 (còn 15 byte), không tràn. Đây chưa phải kiểm tra RX UART điện thực hay mọi đường ngắt.
- DHT11: vòng bắt xung bằng assembly đã thay phần C gây trễ giữa hai cạnh. Mô phỏng 40 bit 65/0/25/0/90 với xung 26/70, 22/65 và 30/75 µs giải mã đúng `41 00 19 00 5A`.
- Review độc lập sau sửa: không còn lỗi firmware quan trọng được phát hiện; cần tiếp tục thử UART RX, DHT/TXS/OLED trên phần cứng.
- Burn-E Programmer 9.00.88: đã xác nhận danh sách AT89S52 và bảng chân. Dừng thao tác khi người dùng chọn tự Verify; không nạp/xóa chip.

## Chưa kiểm chứng

- Người dùng tự nạp/Verify AT89S52 bằng Burn-E. Chưa có Verify PASS trên chip thật, hoặc kiểm tra mọi đường chạy/stack/timing bằng logic analyzer.
- Không có mạch thật: chưa đo điện áp, thạch anh, I²C/UART hoặc chạy màn OLED SSD1315.
- Chưa kết nối AT89S52/C3 thật với ThingsBoard hoặc triển khai HTTPS qua Internet; hiện chỉ demo localhost với dữ liệu giả lập.
- Chưa đặt in PCB; file Gerber chưa được kiểm tra trên công cụ của nhà in.
- Chưa chạy module Wi-Fi nhiều mạng (`wifi_nvs`) trên ESP32-C3 thật; mới build thành công.
- Chưa có `secrets.h` thật (HTTPS host, token, root CA), nên bản build hiện tại chưa gửi được dữ liệu lên ThingsBoard.

## Cập nhật 2026-11-22

- KiCad 10.0.6: ERC 0 lỗi; DRC 0 lỗi, 0 cảnh báo, 0 chân chưa nối, 0 sai khác với sơ đồ nguyên lý.
- PlatformIO `esp32c3`: build thành công, RAM 40.404/327.680 byte, Flash 949.766/1.310.720 byte. `demo`: RAM 40.412/327.680 byte, Flash 949.908/1.310.720 byte.

Các giới hạn này được ghi trong README/hướng dẫn. Chưa nạp thiết bị hoặc tạo dịch vụ cloud ngoài. Tài khoản/thiết bị/profile/rule chain demo chỉ nằm trên ThingsBoard localhost.

## Cập nhật 2026-12-01/02 — mạch thật

Nguồn: `documents/work-log.md` (log ESP32 qua COM16, dữ liệu ThingsBoard Cloud đọc qua API, quan sát của người dùng).

**Đã chạy trên phần cứng:**
- Burn-E nạp và Verify AT89S52 (v0.2.0, v0.4.0, v0.4.1, v0.4.2). Một chip AT89S52 hỏng (Detect `FFFFFF`) sau lần nạp lỗi giữa chừng; chip thay vào nạp bình thường trên cùng mạch.
- DHT11 → AT89S52 → OLED: nhiệt độ, độ ẩm, giờ UTC+7 hiển thị; nút đổi trang.
- UART AT89S52 ↔ ESP32 qua TXS0108E hai chiều: `UART errors=0`.
- ESP32-C3: Wi-Fi, NTP, HTTPS tới ThingsBoard Cloud (HTTP 200). v0.4.1 trở đi: frame M khoảng mỗi 3–4 s, mỗi frame được gửi.
- Công tắc web → ESP32: log `Relay command: OFF/ON/AUTO`; telemetry `relay_manual=true`, `relay=false` khớp lệnh OFF (2026-12-02 18:02).
- Wi-Fi v0.4.3: kết nối DNT khoảng 2 s sau khởi động; OLED có giờ (người dùng xác nhận).
- Người dùng thấy OLED v0.4.2 "nhanh hơn hẳn", nhưng sau đó ảnh chụp cho thấy các dòng độ ẩm/relay/giờ bị chồng lên nhau; v0.4.4 làm chậm I2C lại một ít và vẽ lại toàn bộ định kỳ. v0.4.4 chưa nạp lên mạch tại thời điểm ghi.

**Phát hiện và sửa:** điểm 0,9 °C lạ trên dashboard (lọc ở ESP32 từ v0.4.0); v0.4.0 tính lịch mỗi vòng làm frame thưa còn khoảng 40 s (sửa ở v0.4.1); OLED vẽ chậm do `delay_us` trong từng bit I2C (v0.4.2); Wi-Fi quét sót mạng thì chờ 5 phút (v0.4.3).

**Chưa kiểm chứng:**
- Relay đóng cắt thật: chưa cấp 12 V; relay đang lắp là SRD-05VDC, thiết kế cần SRD-12VDC.
- OLED v0.4.4 trên mạch; dạng sóng I2C qua TXS0108E chưa đo bằng máy hiện sóng/logic analyzer.
- Alarm rules trên ThingsBoard Cloud, chạy dài nhiều giờ, độ chính xác DHT11 so với nhiệt kế chuẩn.
- `test_at89s52_sim.py`: phần DHT11 và R-frame lúc PASS lúc FAIL giữa các lần chạy (cả build v0.2.0), phần S/T luôn PASS; nguyên nhân chưa xác minh.
