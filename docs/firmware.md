# Build, cấu hình và kiểm thử firmware

Phiên bản hiện tại: **v0.4.4**. Mỗi phiên bản là một thư mục `firmware/v<X.Y.Z>/`; bảng thay đổi ở [`firmware/README.md`](../firmware/README.md). Các lệnh dưới đây dùng v0.4.4.

## Phần cứng mặc định

AT89S52 DIP-40 / 11,0592 MHz / 5 V; DHT11 P3.2/12; nút trang P3.3/13; I²C phần mềm SDA P0.3/36, SCL P0.4/35 (vài chục kHz, đi qua TXS0108E; từ v0.4.2 không dùng `delay_us` trong từng bit, v0.4.4 chờ khoảng 4 µs bằng NOP ở mỗi nửa chu kỳ; P0 cực máng hở, kéo lên 10 kΩ R8/R9); UART TX P3.1/11, RX P3.0/10, 9600 8N1. ESP32-C3 SuperMini RX GPIO3, TX GPIO4, OE TXS0108E GPIO10. Xem `hardware/wiring.md`.

## ESP32 — PlatformIO

Đích hiện tại là ESP32-C3 SuperMini 4 MB: dùng cấu hình chip `esp32-c3-devkitm-1` với USB CDC làm console. UART1 nối AT89S52 tại RX=GPIO3, TX=GPIO4; OE=GPIO10. Không dùng Serial2 hoặc sơ đồ chân WROOM cũ. Nếu lần đầu chưa thấy cổng USB để nạp, giữ BOOT, nhấn/thả RESET rồi thả BOOT để vào download mode theo board thực tế. Chừa GPIO18/19 cho USB; không dùng chân strap GPIO2/8/9 cho UART/OE trong thiết kế này.

```powershell
Copy-Item firmware/v0.4.4/esp32/include/secrets.example.h firmware/v0.4.4/esp32/include/secrets.h
# Điền HTTPS origin, device token và CA trong secrets.h.
powershell -ExecutionPolicy Bypass -File D:\Personal-Skills\esp32-wifi-provisioning\scripts\make-wifi-secrets.ps1 -Project firmware/v0.4.4/esp32
pio run -d firmware/v0.4.4/esp32 -e esp32c3
pio run -d firmware/v0.4.4/esp32 -e esp32c3 -t upload --upload-port COM16
pio device monitor -b 115200 --port COM16
```

Trên máy phát triển, ESP32-C3 SuperMini hiện ở COM16; thay bằng cổng thực tế. Trước mỗi lần nạp khi board đang cắm, chạy `pull-wifi-from-board.ps1 -Port COM<n>` rồi `make-wifi-secrets.ps1` theo AGENTS.md; lệnh upload chỉ chạy khi người dùng đã nối đúng board. Environment `demo` tạo số liệu giả, đánh dấu telemetry `demo=true`; không cần AT89S52 cho bài thử cloud. Bản live luôn phát `demo=false`.

Từ v0.4.0, firmware gửi mỗi frame M mới (AT89S52 đo khoảng mỗi 3 s; `SEND_INTERVAL_MS=2000` chỉ là khoảng cách tối thiểu); chờ frame mới sau khi Wi-Fi kết nối lại. Số đo nhảy quá 5 °C hoặc 15 %RH so với lần nhận trước (và số đo đầu tiên sau khởi động) bị giữ lại cho tới khi lần đo sau xác nhận trong khoảng 2 °C / 5 %RH; log ghi `Held back reading ...`. Lý do: đã gặp một điểm 0,9 °C giữa các điểm khoảng 30 °C. HTTPS có timeout, UART chạy task riêng và queue chỉ chứa một bản mới nhất. Lỗi gửi không tạo backlog. ESP32 lấy giờ NTP và gửi UTC cho AT89S52 khoảng mỗi giây; khi chưa đồng bộ thì gửi 0 để AT89S52 báo TIME NOT SYNCED. AT89S52 chỉ giữ bản giờ hiển thị, đánh dấu hết hạn sau 600 vòng lặp không nhận cập nhật (khoảng vài giây). Khi mất Internet nhưng còn nguồn, ESP32 vẫn duy trì giờ đã đồng bộ và tiếp tục gửi cho AT89S52. Mất điện rồi bật lại cần NTP; không có pin giữ giờ. ESP32 gắn timestamp UTC lúc nhận frame đo từ AT89S52. Bộ ESP32 Arduino hiện dùng time_t 32-bit, vì vậy cần nâng toolchain trước mốc năm 2038.

Wi-Fi (module `wifi_nvs` của skill `esp32-wifi-provisioning`, từ v0.4.3): lúc khởi động quét tối đa 3 lần; không thấy mạng đã biết thì vẫn thử mạng kết nối được lần trước; vẫn lỗi thì mở portal `ESP32-Setup-XXXX` và thử lại mạng đã biết mỗi 30 s khi không ai vào portal. Bản trước chỉ thử lại sau 5 phút, nên một lần quét sót mạng làm OLED báo TIME NOT SYNCED suốt 5 phút.

### Điều khiển relay từ web (từ v0.3.0)

ESP32 đọc hai shared attribute của device: `relay_manual` (bật = web điều khiển) và `relay_on`. Task `relay-cmd` GET `attributes?sharedKeys=relay_manual,relay_on` rồi long-poll `/attributes/updates?timeout=20000`, nên thay đổi trên web tới ESP32 trong khoảng 1–2 s. Mỗi giây ESP32 gửi `$R,mode` cho AT89S52 (0 tự động, 1 ép tắt, 2 ép bật); lệnh không được xác nhận lại trong 60 s (`RELAY_COMMAND_STALE_MS`) thì gửi 0. AT89S52 về tự động khi không nhận frame S trong 600 vòng lặp (mất liên lạc ESP32). Lệnh web thắng cả khi cảm biến lỗi. Từ v0.4.0, AT89S52 áp quyết định relay ở mỗi vòng 10 ms, không chờ lần đọc DHT11.

## AT89S52 — nạp HEX bằng Burn-E

Đã chuyển mã sang SDCC cho họ 8051, không dùng XC8. File nạp: [`environment-monitor.hex`](../firmware/v0.4.4/at89s52/release/environment-monitor.hex). Burn-E là phần mềm nạp/so sánh Flash trên chip, không biên dịch C hay kiểm chứng logic firmware. Đã nạp và chạy trên chip thật từ 2026-12-01 (v0.2.0, sau đó v0.4.1, v0.4.2).

**Kinh nghiệm khi nạp (2026-12-01/02):**
- Trước khi bấm Program All, xem ô **Source** phải là đường dẫn `environment-monitor.hex` đúng phiên bản và dòng `0000` khác `FF`. Nút **Read All** (thứ hai, màu xanh) thay bộ đệm bằng nội dung chip; nếu chip trống thì bộ đệm toàn `FF`, nạp và Verify vẫn báo thành công nhưng chip trống, OLED tối.
- Tắt **Clear Buffer When Erase**; đặt **Speed** thấp nhất (1/5) khi có lỗi verify.
- Lúc nạp chỉ cắm Burn-E; rút USB ESP32 và không cấp 12 V. Không cắm/rút chip hoặc J3 khi mạch có điện. Một AT89S52 đã hỏng (Detect ra `FFFFFF`, ID 16777215) sau một lần nạp lỗi giữa chừng trong buổi có nhiều lần cắm rút và hai nguồn; chip thay vào nạp được ngay trên cùng mạch.
- Không để phần mềm khác thao tác cửa sổ Burn-E trong lúc nó đang ghi.

1. Mở Burn-E Programmer 9.00.88, chọn family **AT89S**, device **AT89S52** (không chọn AT89LS51/52). Phiên làm việc đã chọn AT89S52.
2. Tắt nguồn target, nối theo mục J3 trong `hardware/wiring.md`. Cần thạch anh ngoài 11,0592 MHz và EA chân 31 nối +5 V; không giả định một đế ZIF trần đã có đủ các kết nối.
3. Mở HEX nói trên; không dùng config HS/LVP/VPP của PIC. Giữ Mode 1 / no program lock trong lúc kiểm tra để còn đọc/verify Flash.
4. Xác nhận mạch nạp được nhận, chỉ chọn một nguồn target phù hợp. Chạy Write theo hướng dẫn Burn-E, bật Verify After Write rồi kiểm tra thông báo; có thể chạy Verify riêng để so sánh lại. Không đổi lock bits khi chưa cần.
5. Chỉ ghi nhận Verify PASS khi phần mềm đã đọc và so sánh đúng chip thật. Ngắt nguồn trước khi tháo IC/cáp. Kiểm tra cảm biến, OLED, UART và Wi-Fi riêng sau khi nạp.

J3: 1 RST/9; 2 +5V/40; 3 GND/20; 4 MISO P1.6/7; 5 SCK P1.7/8; 6 MOSI P1.5/6. RST tích cực cao; không đưa điện áp VPP của PIC vào mạch. Pinout này đã đối chiếu phần hướng dẫn AT89S52 trong Burn-E đang mở; vẫn kiểm tra chiều đầu cắm thực tế.

### Biên dịch lại khi sửa mã

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File firmware/v0.4.4/at89s52/build.ps1 -SdccPath .tools/sdcc-portable/sdcc/bin/sdcc.exe
```

Script yêu cầu SDCC có thư viện mcs51 small, kiểm tra giới hạn Flash 8 KB/RAM trong và tạo HEX cùng báo cáo/hash nguồn. Cấu hình build, dung lượng và giới hạn kiểm tra nằm tại `release/build-info.json` và `release/memory.txt`. Không dùng model large hoặc RAM ngoài: PCB không có XRAM. Chưa xác nhận timing cảm biến/stack ở mọi đường chạy trên chip thật.

Driver OLED dùng font chữ hoa 5×7 và truyền từng dòng, không cần framebuffer 1.024 byte. Từ v0.4.2 chỉ vẽ lại các dòng thay đổi (nhiệt độ, độ ẩm, relay, giờ); tiêu đề, dòng trống và chân trang chỉ vẽ khi khởi tạo, đổi trang, hoặc (từ v0.4.4) cứ 10 lần đo kèm gửi lại lệnh địa chỉ, để một byte lỗi không nằm mãi trên màn. Từ v0.4.1 dòng giờ được vẽ lại mỗi khi có frame T mới (khoảng 1 lần/giây); đổi epoch sang ngày giờ dùng phép chia 32 bit, chậm trên 8051, nên không được chạy ở mọi vòng lặp (lỗi của v0.4.0 làm frame M thưa còn khoảng 40 s). Hiển thị hai trang qua nút nhấn chống dội; thông báo mạng trên AT89S52 hết hạn nếu không nhận trạng thái ESP32. `LAST SEND` là thời gian ESP32 nhận HTTP 2xx, không khẳng định mọi widget đã cập nhật. OLED dùng địa chỉ 0x3C; chỉnh `board.h` nếu module là 0x3D. Bộ lệnh khởi tạo cần kiểm tra trên SSD1315 thực tế; không coi build là bằng chứng màn hình đã hoạt động.

AT89S52 vẫn đo khi Internet mất. Mọi chờ DHT/I²C có giới hạn; lỗi cảm biến không trở thành số đo 0 hợp lệ. Việc mất nguồn AT89S52/ESP32 hoặc bus I²C bị chập cần thử trực tiếp trong nghiệm thu; đây chưa phải hệ thống công nghiệp tự phục hồi đã kiểm định.

## Giao thức UART

ASCII, kết thúc LF, payload có CRC-8/SMBUS viết hai ký tự hex (polynomial 0x07, init 0, không reflect, xorout 0). Không đưa khoảng trắng vào frame.

```text
$M,sequence,epochUTC,temperature10,humidity10,flags*XX\n
$S,wifiOK,cloudOK,lastSuccessEpochUTC*XX\n
$T,epochUTC*XX\n
$R,mode*XX\n
```

Checksum tính trên phần giữa `$` và `*`, không gồm hai dấu đó. Nhiệt độ/độ ẩm theo đơn vị 0,1; flags bit0 = sensor valid, bit1 = time valid, bit2 = relay đang bật, bit3 = relay do web điều khiển (ESP32 chấp nhận flags tới 15). Frame R (ESP32 → AT89S52): mode 0/1/2 như mục relay; mode khác hoặc CRC sai bị bỏ qua. Khi sensor lỗi flags bit0=0, ESP32 không gửi hai khóa temperature/humidity. Khi nhận frame, ESP32 gắn thời gian của nó nếu đã đồng bộ và cập nhật bit1; AT89S52 dùng giờ phản chiếu từ frame T cho OLED. T=0 hoặc cập nhật quá hạn sẽ xóa trạng thái giờ hợp lệ. Cloud dùng UTC; OLED cộng UTC+7.

Payload HTTP: `{"ts":<epoch_ms>,"values":{"temperature":25.3,"humidity":64.1,"sensor_ok":true,"time_ok":true,"relay":false,"relay_manual":false,"sequence":42,"rssi":-60,"demo":false}}`. Device ID do token xác định, không cần phát token trong payload/log.

## Kiểm tra trên máy

```powershell
# Với C compiler sẵn có:
cc tests/test_protocol.c -o tests/protocol-test
# Trên máy hiện tại có Zig trong .tools:
.tools/ziglang/zig.exe cc tests/test_protocol.c -o tests/protocol-test.exe
tests/protocol-test.exe
python tests/check_artifacts.py
# Sau build AT89S52, kiểm tra mô phỏng lệnh 8051 (không điều khiển Burn-E):
python -u tests/test_at89s52_sim.py --s51 .tools/sdcc-portable/sdcc/bin/s51.exe
# (hoặc s51.exe của SDCC đã cài, ví dụ "C:/Program Files/SDCC/bin/s51.exe")
```

Ghi chú: từ 2026-12-02 phần DHT11 và R-frame của `test_at89s52_sim.py` lúc PASS lúc FAIL giữa các lần chạy, kể cả với build v0.2.0; phần S/T luôn PASS. Nghi do uCsim nhận lệnh trong lúc đang chạy, chưa xác minh. FAIL ở các phần này cần chạy lại trước khi kết luận.

Các kiểm tra này không thay thế đo timing DHT, Verify chip AT89S52 bằng Burn-E, kiểm tra điện áp hoặc import dashboard vào deployment thực tế. HEX đã biên dịch không thay thế kiểm thử chức năng trên mạch thật.
