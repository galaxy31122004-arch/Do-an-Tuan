# CHƯƠNG 4. THI CÔNG, KIỂM THỬ VÀ ĐÁNH GIÁ

Mạch thật đã được chế tạo, lắp ráp và chạy thử trong hai ngày 01–02/12/2026. Chương này trình bày quy trình thi công, nạp chương trình, kế hoạch kiểm thử và các kết quả trên mạch thật.

## 4.1. Quy trình thi công

1. Cắm thử module ESP32-C3 SuperMini và TXS0108E thật vào header trên PCB, xác nhận nhãn chân trên module trùng footprint (khoảng cách hàng đã đối chiếu theo thông số nhà bán: 15,24 mm và 12,7 mm).
2. Đặt in mạch hai lớp 92,5 × 84,7 mm từ gói Gerber và tệp khoan xuất từ KiCad.
3. Hàn linh kiện theo thứ tự từ thấp đến cao:
   - điện trở, diode (R8, R9 nằm dưới module TXS0108E nên hàn sát mặt bo);
   - đế IC, header;
   - tụ, thạch anh, nút nhấn;
   - relay, cầu đấu, jack DC;
   - LM7805, vít tab xuống vùng đồng GND.
4. Chưa cắm AT89S52 và các module. Kiểm tra nguồn trước theo mục 4.3.

## 4.2. Nạp chương trình

- **AT89S52:**
  - Hợp dịch `main.asm` bằng MCU 8051 IDE hoặc trình hợp dịch sdas8051 để tạo tệp HEX.
  - Nạp và kiểm tra lại (verify) bằng mạch nạp Burn-E qua cổng ISP J3 trên bo (Hình 4.1). Khi nạp chỉ cấp nguồn từ Burn-E, rút cáp USB của ESP32-C3 và không cấp 12 V. Nhãn in trên đầu nạp Burn-E theo tên chân của PIC (MCLR, VDD, GND, PGD, PGC, AUX); khi cắm vào J3, chân MCLR trùng chân 1 (RST) của J3.

*Hình 4.1. Đầu nạp Burn-E (thứ tự chân MCLR, VDD, GND, PGD, PGC, AUX) dùng nạp AT89S52 qua cổng ISP J3.*
- **ESP32-C3:**
  - Điền địa chỉ máy chủ, token thiết bị và chứng chỉ CA vào `secrets.h`; sinh danh sách mạng Wi-Fi vào `wifi_secrets.h`.
  - Biên dịch và nạp qua cổng USB-C bằng PlatformIO, khi bo **chưa** cấp nguồn 12 V.
- **ThingsBoard:**
  - Tạo thiết bị `ENV-MONITOR-01` và import dashboard.
  - Tạo bốn thuộc tính ngưỡng và cấu hình luật cảnh báo trong hồ sơ thiết bị.

## 4.3. Kế hoạch kiểm thử

**Bảng 4.1. Kịch bản kiểm thử trên mạch thật**

| STT | Hạng mục | Cách thực hiện | Tiêu chí đạt |
|---|---|---|---|
| 1 | Ngắn mạch nguồn | Đo điện trở giữa +12V, +5V, +3V3 và GND khi chưa cấp nguồn | Không có ngắn mạch |
| 2 | Chống ngược cực | Cấp 12 V ngược cực qua nguồn có giới hạn dòng | Mạch không nhận điện, không hỏng linh kiện |
| 3 | Điện áp nguồn | Cấp 12 V, đo TP1, TP2 | +5V nằm trong 4,75–5,25 V; +3V3 khoảng 3,3 V |
| 4 | Nhiệt LM7805 | Chạy liên tục 30 phút khi Wi-Fi hoạt động, đo nhiệt độ tab | Tab không quá khoảng 80 °C |
| 5 | Dao động, reset | Cắm AT89S52, đo dao động ở chân XTAL, nhấn SW2 | Có dao động 11,0592 MHz; chương trình khởi động lại |
| 6 | OLED | Quan sát màn hình sau khi ESP32 bật OE | Hiện trang 0 đúng bố cục |
| 7 | DHT11 | So số đo với nhiệt ẩm kế tham chiếu ở nhiều thời điểm | Sai lệch trong sai số công bố của DHT11 |
| 8 | Lỗi cảm biến | Rút DHT11 | OLED báo SENSOR ERROR; relay tắt; cloud nhận `sensor_ok = false` |
| 9 | Nút đổi trang | Nhấn SW1 nhiều lần | Chuyển trang đúng, không nhảy hai lần |
| 10 | UART | Theo dõi Serial ESP32 hoặc dùng logic analyzer | Khung M khoảng 3 s/lần; không có lỗi CRC |
| 11 | NTP và giờ | Bật Wi-Fi | OLED hiện ngày giờ UTC+7 đúng |
| 12 | Gửi cloud | Theo dõi dashboard | Có bản ghi mới khoảng 3 s/lần; HTTP 2xx |
| 13 | Mất mạng | Tắt router rồi bật lại | OLED báo OFFLINE; vẫn đo và hiển thị; tự kết nối lại |
| 14 | Relay | Làm nóng cảm biến lên trên 32 °C rồi để nguội dưới 30 °C | Relay bật ở ≥ 32 °C, nhả ở ≤ 30 °C; tải qua NO đóng/cắt đúng |
| 15 | Cảnh báo | Đặt ngưỡng thấp hơn giá trị hiện tại trên dashboard | Cảnh báo được tạo, rồi tự xóa khi trở lại trong ngưỡng |
| 16 | Xuất CSV | Chọn khoảng thời gian và xuất dữ liệu | Tệp CSV có đúng các cột và khoảng thời gian đã chọn |

## 4.4. Kết quả

Kết quả kiểm thử phần mềm (Chương 3, mục 3.6) đã đạt. Hình 4.2 là mạch sau khi lắp đủ linh kiện và module. Trong các lần chạy thử, mạch được cấp nguồn qua cổng USB của ESP32-C3, chưa cấp 12 V. Relay đang lắp trên mạch là loại SRD-05VDC, khác thiết kế (SRD-12VDC), nên phải thay trước khi cấp 12 V. Vì vậy các hạng mục nguồn 12 V và relay đóng cắt tải chưa được thử.

*Hình 4.2. Mạch thực tế sau khi lắp ráp.*

Bảng 4.2 tóm tắt tình trạng từng hạng mục của Bảng 4.1.

**Bảng 4.2. Tình trạng kiểm thử trên mạch thật**

| STT | Hạng mục | Kết quả | Ghi chú |
|---|---|---|---|
| 1–4 | Nguồn 12 V, chống ngược cực, nhiệt LM7805 | Chưa thử | Mạch chạy bằng nguồn USB |
| 5 | Dao động, reset | Gián tiếp | Chương trình chạy; chưa đo XTAL |
| 6 | OLED | Đạt | Hình 4.3 |
| 7 | DHT11 so với nhiệt kế chuẩn | Chưa thử | |
| 8 | Lỗi cảm biến | Đạt | OLED báo lỗi, relay tắt (Hình 4.4) |
| 9 | Nút đổi trang | Đạt | Chuyển được hai trang |
| 10 | UART | Đạt | 0 lỗi CRC; khung M khoảng 3–4 s |
| 11 | NTP và giờ | Đạt | Giờ UTC+7 trên OLED |
| 12 | Gửi cloud | Đạt | HTTP 200 (Hình 3.3) |
| 13 | Mất mạng | Chưa thử | |
| 14 | Relay theo nhiệt độ | Chưa thử | Chưa cấp 12 V, chưa thay relay |
| 15 | Cảnh báo | Chưa thử | Chưa thử trên ThingsBoard Cloud |
| 16 | Xuất CSV | Chưa thử | |

Chi tiết các hạng mục đã đạt:

- **OLED (mục 6), NTP và giờ (mục 11):** màn hình hiện trang 0 đúng bố cục, gồm nhiệt độ, độ ẩm, trạng thái relay và ngày giờ UTC+7 (Hình 4.3).
- **Lỗi cảm biến (mục 8):** khi DHT11 chưa nối đúng, OLED báo `SENSOR ERROR` và `CHECK DHT11`, relay ở trạng thái tắt (Hình 4.4).
- **UART (mục 10):** ESP32-C3 nhận khung M khoảng 3 giây một lần, bộ đếm lỗi CRC bằng 0 trong các lần theo dõi.
- **Gửi cloud (mục 12):** mỗi khung mới được gửi lên ThingsBoard Cloud qua HTTPS, máy chủ trả về HTTP 200; dashboard hiển thị dữ liệu thật (Hình 3.3).
- **Điều khiển relay từ web:** lệnh bật/tắt từ dashboard tới được ESP32-C3 và AT89S52; dữ liệu gửi lên phản ánh đúng chế độ điều khiển. Cuộn relay chưa được cấp điện nên chưa kiểm tra tiếp điểm đóng cắt tải.

*Hình 4.3. OLED hiển thị nhiệt độ, độ ẩm, trạng thái relay và giờ sau khi đồng bộ NTP.*

*Hình 4.4. OLED báo lỗi cảm biến khi DHT11 chưa nối đúng.*

Trong quá trình chạy thử đã phát hiện và sửa một số lỗi firmware: một số đo bất thường (0,9 °C) được lọc ở ESP32-C3; vòng lặp AT89S52 chậm do tính ngày giờ ở mỗi vòng; OLED vẽ chậm do hàm trễ trong từng bit I²C; ESP32-C3 chờ quá lâu khi lần quét Wi-Fi đầu tiên không thấy mạng.

## 4.5. Đánh giá

**Ưu điểm của thiết kế:**

- Phân chia rõ vai trò: AT89S52 đo, hiển thị và điều khiển; ESP32-C3 lo kết nối mạng. Mất mạng không ảnh hưởng chức năng tại chỗ.
- Giao thức khung có CRC giúp phát hiện lỗi truyền.
- Chuyển mức logic bằng TXS0108E, chân OE được điều khiển theo trình tự khi khởi động.
- Relay tách nguồn 12 V, điều khiển qua opto, mặc định tắt khi reset và khi cảm biến lỗi.
- Dữ liệu giả lập luôn được đánh dấu rõ, không lẫn với số đo thật.

**Hạn chế:**

- DHT11 có độ chính xác và dải đo hạn chế.
- Bản ghi trong thời gian mất mạng không được lưu bù.
- LM7805 tỏa nhiệt đáng kể khi cấp nguồn 12 V.
- Ngưỡng tự động của relay cố định trong firmware; dashboard chỉ bật/tắt relay trực tiếp, chưa đổi được ngưỡng.
- Chưa thử trên mạch thật: nguồn 12 V, chống ngược cực, nhiệt LM7805, relay đóng cắt tải, mất mạng, luật cảnh báo và xuất CSV (Bảng 4.2).