# CHƯƠNG 3. THIẾT KẾ PHẦN MỀM

## 3.1. Tổng quan phần mềm

Phần mềm gồm ba thành phần:

- **Firmware AT89S52:**
  - Viết hoàn toàn bằng hợp ngữ 8051 theo cú pháp ASM51, gồm một tệp `main.asm`; biên dịch được bằng MCU 8051 IDE hoặc trình hợp dịch mã nguồn mở sdas8051 của bộ SDCC.
  - Chương trình chiếm khoảng 2,8 KB trong 8 KB Flash.
  - Đảm nhiệm đọc cảm biến, hiển thị OLED, điều khiển relay và gửi bản ghi đo qua UART.
- **Firmware ESP32-C3:**
  - Viết bằng Arduino framework trên PlatformIO.
  - Đảm nhiệm kết nối Wi-Fi, đồng bộ NTP, gửi dữ liệu lên ThingsBoard và báo trạng thái về AT89S52.
- **Dashboard ThingsBoard:**
  - Tệp cấu hình JSON được sinh bằng script Python, import vào nền tảng.
  - Hiển thị số đo, lịch sử, cảnh báo và trạng thái relay.

Hai vi điều khiển trao đổi với nhau bằng các khung văn bản ASCII có mã kiểm tra lỗi CRC-8. Phía ESP32-C3 dùng tệp `common/protocol.h`; phía AT89S52 cài đặt cùng thuật toán bằng hợp ngữ.

## 3.2. Giao thức truyền giữa AT89S52 và ESP32-C3

### 3.2.1. Cấu trúc khung

Thông số đường truyền UART: 9600 bit/s, 8N1. Mỗi khung có dạng:

```text
$<loại>,<trường 1>,<trường 2>,...*<CRC>\n
```

- Khung bắt đầu bằng ký tự `$` và kết thúc bằng ký tự xuống dòng.
- CRC là hai chữ số hex. Giá trị này là mã CRC-8 (đa thức 0x07, giá trị đầu 0x00, chuẩn CRC-8/SMBUS) tính trên các ký tự nằm giữa `$` và `*`.
- Bên nhận bỏ những khung sai CRC, sai định dạng hoặc có giá trị ngoài miền hợp lệ.

**Bảng 3.1. Các loại khung**

| Khung | Chiều | Nội dung | Chu kỳ |
|---|---|---|---|
| `M` | AT89S52 → ESP32 | `M,<số thứ tự>,<epoch>,<nhiệt độ×10>,<độ ẩm×10>,<cờ>` | Thiết kế 2 s; đo thực tế khoảng 3 s |
| `S` | ESP32 → AT89S52 | `S,<Wi-Fi>,<cloud>,<epoch lần gửi thành công cuối>` | 1 s |
| `T` | ESP32 → AT89S52 | `T,<epoch UTC>`, gửi 0 khi chưa đồng bộ giờ | Khoảng 1 s |
| `R` | ESP32 → AT89S52 | `R,<chế độ>`: 0 tự động, 1 tắt, 2 bật relay theo lệnh web | Khi đổi trên dashboard |

Byte cờ trong khung M có bốn bit có nghĩa. Vì vậy bên nhận chỉ chấp nhận giá trị cờ trong khoảng 0–15.

- Bit 0: số đo cảm biến hợp lệ.
- Bit 1: thời gian UTC hợp lệ.
- Bit 2: relay đang bật.
- Bit 3: relay đang do web điều khiển.

Nhiệt độ và độ ẩm truyền dạng số nguyên gấp 10 lần giá trị thật, để không phải xử lý số thực trên AT89S52. Ví dụ, khung `$M,125,1762581005,315,650,5*xx` cho biết: bản ghi thứ 125, nhiệt độ 31,5 °C, độ ẩm 65,0 %, cảm biến hợp lệ và relay đang bật.

### 3.2.2. Xử lý lỗi đường truyền

- **AT89S52:**
  - Nhận khung bằng ngắt nối tiếp, ghi vào bộ đệm 48 byte.
  - Khung bị cắt ngang hoặc sai CRC thì bỏ qua.
  - Nếu quá khoảng 6 s không nhận được khung S hợp lệ, AT89S52 coi Wi-Fi và cloud là mất kết nối và hiển thị trạng thái tương ứng.
- **ESP32:**
  - Nhận khung trong một tác vụ FreeRTOS riêng. Vì vậy các khung UART vẫn được đọc liên tục trong lúc vòng lặp chính bị chặn bởi kết nối HTTPS.
  - Đếm số khung lỗi và in ra cổng Serial để chẩn đoán.

## 3.3. Firmware AT89S52

### 3.3.1. Cấu hình phần cứng

- **Timer 1:** chế độ tự nạp lại 8 bit, TH1 = 0xFD, tạo tốc độ baud 9600 với thạch anh 11,0592 MHz.
- **Cổng nối tiếp:** chế độ 1 (SCON = 0x50), bật ngắt nối tiếp.
- **Timer 0:** chế độ 16 bit, dùng để tạo trễ và đo độ rộng xung khi đọc DHT11. Mỗi nhịp của Timer 0 bằng 12 / 11,0592 MHz ≈ 1,085 µs.
- **Khởi động:** ngay khi khởi động, P1, P2, P3 được đặt mức cao. Nhờ đó P1.0 ở mức cao và relay tắt.

### 3.3.2. Tổ chức chương trình hợp ngữ

**Bảng 3.2. Bố trí bộ nhớ RAM trong của AT89S52**

| Vùng địa chỉ | Nội dung |
|---|---|
| 00h–07h | Bank thanh ghi 0, dùng cho chương trình chính |
| 08h–0Fh | Bank thanh ghi 1, dùng riêng cho chương trình ngắt UART |
| 20h–21h | 16 biến bit: cờ nhận khung, cờ vẽ lại, trạng thái relay, Wi-Fi, cloud, trang hiển thị |
| 30h–76h | Biến byte: số đo, số thứ tự, epoch (số 32 bit lưu byte thấp trước), ngày giờ, dòng chữ OLED |
| 80h–AFh | Bộ đệm nhận UART 48 byte, truy cập gián tiếp qua R0 |
| B0h–FFh | Ngăn xếp |

- **Vectơ ngắt:** địa chỉ 0000h nhảy tới chương trình chính; 0023h nhảy tới chương trình ngắt UART. Ngắt lưu PSW, ACC và chuyển sang bank 1 nên không làm hỏng thanh ghi của chương trình chính.
- **Chương trình con chính:** `DHT_READ`/`DHT_CAP` (đọc cảm biến), `I2C_START`, `I2C_STOP`, `I2C_WRITE` (I²C mềm), `OLED_CMD`, `OLED_LINE`, `SCREEN` (hiển thị), `CONTROL` (phân tích khung nhận), `MEASURE` (gửi khung M), `CRC_UPD` (CRC-8), `DIVN` (chia số 32 bit), `TO_TIME` (đổi epoch sang ngày giờ).
- **Số học 32 bit:** 8051 chỉ có phép tính 8 bit. Phép chia số 32 bit cho 10, 24, 60 dùng thuật toán dịch trái và trừ (32 vòng). Phép nhân 10 khi đọc số thập phân dùng lệnh `MUL AB` cho từng byte và cộng phần nhớ sang byte kế tiếp; nếu còn nhớ ở byte cao nhất thì số bị tràn và khung bị bỏ.
- **Hằng số:** bảng font, bảng lệnh khởi tạo OLED, số ngày trong tháng và các chuỗi hiển thị lưu trong bộ nhớ chương trình, đọc bằng lệnh `MOVC A,@A+DPTR`.

### 3.3.3. Vòng lặp chính

Chương trình chạy một vòng lặp vô hạn, mỗi vòng có trễ 10 ms. Biến `tick` đếm từ 0 đến 199, tức một chu kỳ thiết kế khoảng 2 s. Thời gian đọc DHT11, xử lý khung và vẽ OLED cộng thêm vào các vòng, nên trên mạch thật khung M đến ESP32-C3 khoảng 3 s một lần. Mỗi vòng thực hiện:

1. Xử lý khung điều khiển đã nhận (S, T hoặc R) nếu có: cập nhật trạng thái Wi-Fi/cloud, đồng bộ đồng hồ hoặc đổi chế độ relay.
2. Cập nhật đồng hồ phần mềm đã đồng bộ từ khung T.
3. Đọc nút đổi trang và chống dội: nút phải được giữ liên tục khoảng 50 ms (5 vòng) mới được tính là một lần nhấn. Mỗi lần nhấn chuyển giữa trang 0 và trang 1.
4. Khi `TICK = 0` (khoảng 2 s một lần): đọc DHT11 và cập nhật quyết định của bộ điều nhiệt.
5. Áp trạng thái relay ở mọi vòng, để lệnh từ web có tác dụng ngay.
6. Khi `TICK = 0`: tăng số thứ tự bản ghi và gửi khung M.
7. Giữa hai lần đo, chỉ vẽ lại dòng giờ khi có khung T mới; vẽ lại màn hình khi có thay đổi.

*Hình 3.1. Lưu đồ vòng lặp chính firmware AT89S52.*

### 3.3.4. Đọc cảm biến DHT11

1. AT89S52 kéo chân P3.2 xuống mức thấp trong 18 ms rồi thả ra.
2. Chương trình con `DHT_CAP` bắt 40 bit dữ liệu. Trong lúc đọc, ngắt nối tiếp bị tắt để không làm lệch thời gian đo xung.
3. Với mỗi bit, Timer 0 đo độ rộng mức cao:
   - lớn hơn 40 nhịp (khoảng 43 µs) là bit 1, ngược lại là bit 0;
   - nếu quá 110 nhịp (khoảng 119 µs) không có sườn xung thì báo lỗi.
4. Sau khi nhận đủ 5 byte, chương trình kiểm tra tổng kiểm tra và giới hạn (độ ẩm ≤ 100, nhiệt độ ≤ 50, phần thập phân ≤ 9). Nếu sai, lần đọc đó bị coi là lỗi.
5. Nhiệt độ ×10 được tính bằng `MUL AB`: byte nguyên × 10 cộng byte thập phân.

### 3.3.5. Điều khiển relay có trễ

Relay được điều khiển theo nhiệt độ với vùng trễ (hysteresis) 2 °C. Vùng trễ tránh cho relay đóng cắt liên tục khi nhiệt độ dao động quanh một ngưỡng.

- Nhiệt độ ≥ 32,0 °C thì bật relay.
- Nhiệt độ ≤ 30,0 °C thì tắt relay.
- Trong khoảng giữa hai ngưỡng thì giữ nguyên trạng thái cũ.
- Nếu đọc DHT11 lỗi, relay tắt để an toàn.

Chương trình so sánh nhiệt độ ×10 (số 16 bit) với 320 và 301 bằng phép trừ có nhớ `SUBB`. Khi có lệnh web (khung R), chế độ web được ưu tiên; mất liên lạc với ESP32-C3 quá khoảng 6 s thì relay trở về tự động. Trạng thái relay được gửi lên cloud qua bit 2 và bit 3 của byte cờ trong khung M.

### 3.3.6. Giao tiếp I²C và hiển thị OLED

- **I²C bằng phần mềm:** các chương trình con START, STOP và ghi byte điều khiển trực tiếp chân P0.3 (SDA) và P0.4 (SCL). Cổng P0 là cực máng hở: ghi 1 là thả đường dây, điện trở R8, R9 kéo lên mức cao; ghi 0 là kéo xuống.
  - Khi thả đường SCL, chương trình chờ SCL thực sự lên mức cao trước khi tiếp tục, vì thiết bị nhận có thể giữ SCL ở mức thấp để làm chậm bus (clock stretching).
  - Mỗi byte gửi đi được kiểm tra bit ACK.
  - Sau mỗi lần đổi SDA và khi SCL ở mức cao, chương trình chèn 4 lệnh `NOP` (khoảng 4,3 µs) để tín hiệu qua TXS0108E kịp ổn định.
  - Cứ 10 bản ghi, chương trình gửi lại lệnh định địa chỉ và vẽ lại toàn bộ màn hình, để một byte lỗi trên bus không nằm lại trên màn hình.
- **Hiển thị chữ:** bảng font 5 × 7 điểm lưu trong bộ nhớ chương trình. Mỗi dòng chữ tương ứng một trang 8 điểm của SSD1315, nên màn hình có 8 dòng, mỗi dòng tối đa khoảng 21 ký tự.
- **Khởi tạo lại OLED:** ESP32 bật chân OE của TXS0108E chậm hơn AT89S52 khoảng 100 ms. Vì vậy nếu lần khởi tạo OLED đầu tiên thất bại, chương trình thử khởi tạo lại ở các lần vẽ màn hình sau.

**Bảng 3.3. Nội dung hai trang OLED**

| Dòng | Trang 0 – Môi trường | Trang 1 – Mạng |
|---|---|---|
| 0 | ENVIRONMENT MONITOR | NETWORK STATUS |
| 2 | TEMP: xx.x C (hoặc SENSOR ERROR) | WIFI: CONNECTED / OFFLINE |
| 4 | HUM: xxx.x % (hoặc CHECK DHT11) | CLOUD: HTTP OK / WAIT / ERROR |
| 5 | RELAY: ON / OFF (thêm WEB khi do web điều khiển) | — |
| 6 | Ngày giờ UTC+7 hoặc TIME NOT SYNCED | LAST SEND: hh:mm:ss hoặc NONE |
| 7 | BTN: CHANGE PAGE | BTN: CHANGE PAGE |

### 3.3.7. Đồng hồ hiển thị

- AT89S52 không có module đồng hồ thời gian thực. ESP32-C3 gửi khung T mỗi giây; AT89S52 lưu giá trị epoch UTC nhận được. Nếu quá khoảng 6 s không có khung T, giờ được coi là không hợp lệ.
- Khi hiển thị, epoch được cộng 25 200 s (7 giờ) rồi đổi sang ngày, tháng, năm, giờ, phút, giây. Phép đổi hỗ trợ các năm từ 2000 đến 2099.
- Nếu chưa nhận được giờ hợp lệ, màn hình hiện "TIME NOT SYNCED".

## 3.4. Firmware ESP32-C3

### 3.4.1. Khởi động

1. Đặt GPIO10 (nối chân OE của TXS0108E) ở mức thấp, rồi khởi tạo UART1 với tốc độ 9600 bit/s, RX = GPIO3, TX = GPIO4.
2. Chờ 100 ms cho nguồn ổn định, sau đó đưa OE lên mức cao để bật bộ chuyển mức.
3. Kết nối Wi-Fi ở chế độ station và bật tự kết nối lại.
4. Cấu hình NTP với máy chủ `pool.ntp.org` và `time.google.com`.
5. Tạo tác vụ FreeRTOS `host-uart` để xử lý UART.

Địa chỉ máy chủ, mã truy cập thiết bị (token) và chứng chỉ CA được khai báo trong tệp `secrets.h`. Danh sách mạng Wi-Fi nằm trong tệp sinh tự động `wifi_secrets.h` và được lưu vào bộ nhớ NVS của ESP32. Hai tệp này không đưa lên kho mã nguồn. Nếu không vào được mạng nào đã lưu, ESP32 mở điểm phát `ESP32-Setup-XXXX` để nhập mạng mới. Nếu cấu hình máy chủ còn để giá trị mẫu, firmware không gửi dữ liệu lên ThingsBoard.

### 3.4.2. Tác vụ UART

- Ghép các ký tự nhận được thành khung, kiểm tra CRC và phân tích khung M.
- Khi khung M hợp lệ, ghi bản ghi vào hàng đợi một phần tử. Bản ghi mới ghi đè bản ghi cũ, nên hàng đợi luôn giữ số đo mới nhất.
- Lọc số đo bất thường: nếu nhiệt độ lệch quá 5 °C hoặc độ ẩm lệch quá 15 %RH so với số đo được chấp nhận trước đó, bản ghi bị giữ lại; chỉ khi bản ghi kế tiếp gần nó (trong 2 °C và 5 %RH) thì giá trị mới mới được chấp nhận. Nhờ vậy một lần đọc sai đơn lẻ (ví dụ 0,9 °C giữa hai lần đo khoảng 30 °C) không được gửi lên. Bản ghi báo lỗi cảm biến không qua bộ lọc này.
- Gắn dấu thời gian UTC tại thời điểm nhận khung nếu ESP32 đã đồng bộ NTP.
- Mỗi giây gửi khung S chứa trạng thái Wi-Fi, trạng thái cloud và thời điểm gửi thành công gần nhất. Trạng thái cloud chỉ báo "OK" nếu lần gửi thành công gần nhất cách đó không quá 30 s.
- Gửi khung T chứa giờ UTC hiện tại, xen giữa hai khung S.

### 3.4.3. Gửi dữ liệu lên ThingsBoard

Vòng lặp chính gửi mỗi bản ghi mới (khoảng 3 s một lần) nếu thỏa đủ các điều kiện sau:

- đã kết nối Wi-Fi;
- đã đồng bộ giờ;
- có bản ghi mới, nhận cách đó không quá 6 s.

Dữ liệu gửi bằng HTTPS POST tới địa chỉ `/api/v1/<token>/telemetry`, có kiểm tra chứng chỉ máy chủ. Ví dụ nội dung gửi:

```json
{"ts":1762581005000,"values":{"temperature":31.5,"humidity":65.0,"sensor_ok":true,
 "time_ok":true,"relay":true,"sequence":125,"rssi":-58,"demo":false}}
```

*Ví dụ minh họa định dạng, không phải số đo thật.*

- Khi cảm biến lỗi, ESP32 không gửi trường nhiệt độ và độ ẩm, chỉ gửi `sensor_ok: false`. Nhờ vậy nền tảng không lưu giá trị 0 giả.
- Gửi thất bại thì bỏ qua bản ghi đó, không lưu bù. Khi mất Wi-Fi, ESP32 tự kết nối lại; sau 60 s vẫn mất mạng thì quét và chuyển sang mạng đã lưu khác.
- Chế độ `DEMO_MODE` sinh dữ liệu giả để thử dashboard khi chưa có mạch. Mọi bản ghi gửi ở chế độ này có cờ `demo: true` để phân biệt với số đo thật.

*Hình 3.2. Lưu đồ firmware ESP32-C3.*

## 3.5. Dashboard ThingsBoard

Dashboard `environment-monitor.json` được sinh bằng script `dashboard/generate.py` từ các widget chuẩn của ThingsBoard và gồm 14 widget:

- **Thẻ số đo:**
  - nhiệt độ, độ ẩm;
  - trạng thái thiết bị trực tuyến;
  - cảm biến hợp lệ, đồng bộ thời gian;
  - chế độ mô phỏng;
  - trạng thái relay (quạt).
- **Hai biểu đồ lịch sử** (nhiệt độ, độ ẩm): chọn được khoảng thời gian; vẽ dạng đường liền theo thời gian thực, mặc định 15 phút gần nhất.
- **Bảng lịch sử bản ghi:** xuất được tệp CSV.
- **Biểu mẫu ngưỡng cảnh báo:** nhập bốn ngưỡng nhiệt độ thấp/cao và độ ẩm thấp/cao, lưu dưới dạng thuộc tính phía máy chủ (server attribute) của thiết bị.
- **Bảng lịch sử cảnh báo.**
- **Hai công tắc điều khiển relay:** *Manual control* (chuyển sang điều khiển từ web) và *Relay switch* (bật/tắt). Hai công tắc ghi thuộc tính dùng chung (shared attribute) của thiết bị; ESP32-C3 nhận thay đổi trong khoảng 1–2 giây và gửi lệnh xuống AT89S52.

Luật cảnh báo cấu hình trong hồ sơ thiết bị (device profile). Cảnh báo được tạo khi `sensor_ok = true` và giá trị vượt ngưỡng, và được xóa khi giá trị trở lại trong ngưỡng. Các ngưỡng này chỉ dùng trên nền tảng, không gửi xuống AT89S52.

Hình 3.3 là dashboard trên ThingsBoard Cloud khi mạch thật đang gửi dữ liệu.

*Hình 3.3. Giao diện dashboard ThingsBoard Cloud với dữ liệu thật từ mạch (ngày 02/12/2026).*

## 3.6. Kiểm thử phần mềm

Các kiểm thử phần mềm đã có trong thư mục `tests/`:

- `test_protocol.c`: kiểm tra hàm CRC, phân tích khung và chuyển đổi ngày giờ trên máy tính.
- `test_at89s52_asm_sim.py`: chạy mã máy của chương trình hợp ngữ trên trình mô phỏng uCsim, không cần phần cứng. Kịch bản kiểm tra: vòng lặp chính gửi khung M đúng CRC, relay bật ở 33,5 °C, dòng giờ UTC+7 trên OLED, khung S và trang mạng, giải mã xung DHT11 (22–30 µs và 65–75 µs), khung R đúng và các khung lỗi. Tất cả kịch bản đạt.
- `check_artifacts.py`: kiểm tra cấu trúc dashboard, danh sách linh kiện, tổng kiểm tra (checksum) và mã băm của tệp HEX AT89S52.

Đây là kiểm thử phần mềm, không thay thế kiểm thử trên mạch thật ở Chương 4.

## 3.7. Kết luận chương

Chương 3 đã trình bày giao thức khung có CRC giữa hai vi điều khiển, firmware AT89S52, firmware ESP32-C3 và dashboard ThingsBoard.

- Firmware AT89S52 đảm nhiệm đo, hiển thị hai trang và điều khiển relay có trễ.
- Firmware ESP32-C3 đảm nhiệm Wi-Fi, NTP và gửi dữ liệu qua HTTPS.
- Dashboard cung cấp số đo, lịch sử, xuất CSV và cảnh báo.
- Phần đo, hiển thị và điều khiển relay tại chỗ vẫn chạy độc lập khi mất kết nối mạng.
