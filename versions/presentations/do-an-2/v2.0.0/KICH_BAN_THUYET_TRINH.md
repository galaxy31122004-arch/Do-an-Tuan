# Kịch bản thuyết trình Đồ án 2 (v2.0.0)

**Thời lượng:** đọc đủ khoảng 15–17 phút (ước tính). Nếu thiếu giờ, chỉ đọc `LOI_NOI.md`, khoảng 8–9 phút. Mục "Giải thích từ khó" và "Tại sao" để người trình bày tự hiểu và trả lời khi hội đồng hỏi, không cần đọc hết.

**Mạch của phần này:** bài toán là gì → hệ thống chia khối thế nào → từng khối phần cứng thiết kế ra sao → phần mềm nối các khối → mạch thật chạy được đến đâu → còn thiếu gì.

**Mạch kiến thức:** Chương 1 (linh kiện, giao thức) → Chương 2 (phần cứng từng khối, KiCad) → Chương 3 (giao thức khung, firmware, dashboard) → Chương 4 (thi công, kiểm thử). Số mục dưới đây theo báo cáo v1.1.1.

## Slide 1: Mở đầu

**Lời nói:** "Kính chào thầy cô và các bạn. Nhóm em gồm Phạm Thanh Tuấn và Nguyễn Quốc Sinh, lớp Kỹ thuật điện tử – viễn thông K46, dưới sự hướng dẫn của thầy Nguyễn Đỗ Dũng. Đề tài của nhóm là thiết kế hệ thống giám sát nhiệt độ, độ ẩm sử dụng AT89S52, ESP32-C3 và nền tảng IoT. Ảnh bên phải là mạch thật nhóm đã chế tạo."

**Chuyển ý:** "Trước hết, em xin trình bày vì sao nhóm chọn đề tài này."

## Slide 2: 1. Đặt vấn đề và mục tiêu

**Trong báo cáo:** Mở đầu, mục 1 và 2; mục 3 (phạm vi).

**Giải thích từ khó:**
- **IoT (Internet vạn vật):** thiết bị tự gửi số đo lên Internet để người dùng xem từ xa.
- **ThingsBoard:** nền tảng IoT mã nguồn mở, nhận dữ liệu từ thiết bị, lưu theo thời gian, vẽ dashboard và tạo cảnh báo.
- **Relay trễ (hysteresis):** bật và tắt ở hai ngưỡng khác nhau để relay không đóng cắt liên tục.

**Lời nói:** "Nhiệt ẩm kế thông thường chỉ cho xem số đo tại chỗ: vắng mặt thì không xem được, không có lịch sử và không tự cảnh báo khi vượt ngưỡng. Nhóm đặt bốn mục tiêu: đo và hiển thị tại chỗ, gửi dữ liệu lên Internet, điều khiển relay theo nhiệt độ, và tự thiết kế mạch in."

**Tại sao dùng cả AT89S52 lẫn ESP32-C3, không dùng một mình ESP32?** AT89S52 họ 8051 là đối tượng học trong chương trình, phù hợp để thực hành lập trình ở mức thanh ghi (đọc cảm biến, I²C, UART). ESP32-C3 có sẵn Wi-Fi, lo phần mạng. Tách vai trò thì mất mạng không ảnh hưởng phần đo và điều khiển tại chỗ.

**Phạm vi (nói khi bị hỏi):** một thiết bị, một tài khoản; cảnh báo xử lý trên nền tảng, relay theo ngưỡng cố định trong firmware; mất mạng thì vẫn đo, hiển thị, điều khiển nhưng không lưu bù dữ liệu.

**Nhấn mạnh:** "Hệ thống vừa đo tại chỗ, vừa xem được từ xa."

**Chuyển ý:** "Để làm được bốn việc đó, nhóm chia hệ thống thành các khối như sau."

## Slide 3: 2. Sơ đồ khối

**Trong báo cáo:** mục 1.1 (mô hình bốn lớp), mục 2.2, Hình 2.1.

**Giải thích từ khó:**
- **Lớp thiết bị, lớp kết nối, lớp ứng dụng:** cách chia hệ IoT: lớp đo và điều khiển, lớp đưa dữ liệu lên mạng, lớp lưu trữ và hiển thị cho người dùng.
- **NTP:** giao thức lấy giờ chuẩn qua Internet.
- **HTTPS:** HTTP có mã hóa TLS; thiết bị kiểm tra chứng chỉ máy chủ trước khi gửi.

**Lời nói:** "Hệ thống có ba phần. AT89S52 là lớp thiết bị: đọc DHT11, hiển thị OLED và điều khiển relay. ESP32-C3 là lớp kết nối: lo Wi-Fi, lấy giờ NTP và gửi dữ liệu qua HTTPS. ThingsBoard là lớp ứng dụng: lưu dữ liệu, hiển thị dashboard và cảnh báo. Giữa AT89S52 và ESP32-C3 có bộ chuyển mức TXS0108E vì hai bên làm việc ở 5 V và 3,3 V."

**Tại sao AT89S52 hiển thị được giờ mà không có module RTC?** ESP32-C3 đồng bộ giờ UTC qua NTP rồi gửi xuống AT89S52 mỗi giây bằng khung T; AT89S52 cộng 7 giờ để hiện giờ Việt Nam (mục 1.10, 3.3.7).

**Nhấn mạnh:** "Mất mạng chỉ mất phần trên Cloud, phần đo và relay tại chỗ vẫn chạy."

**Chuyển ý:** "Em xin đi vào từng khối, bắt đầu từ nguồn và vi điều khiển."

## Slide 4: 3.1 Khối nguồn và AT89S52

**Trong báo cáo:** mục 2.3 (nguồn), 2.3.2 (tỏa nhiệt), 2.4 và Bảng 2.1 (chân AT89S52), 1.2, 1.9.

**Giải thích từ khó:**
- **Diode Schottky SR360:** diode sụt áp thấp (khoảng 0,5 V), mắc nối tiếp để chống cắm ngược cực.
- **LM7805:** ổn áp tuyến tính 5 V; phần áp chênh tỏa thành nhiệt.
- **I²C mềm:** AT89S52 không có khối I²C, nên phần mềm tự điều khiển hai chân SDA, SCL.
- **ISP:** nạp chương trình ngay trên mạch qua cổng J3, dùng mạch nạp Burn-E.

**Lời nói:** "Nguồn 12 V vào qua jack DC hoặc cầu đấu, qua diode SR360 chống ngược cực, rồi LM7805 hạ xuống 5 V cho AT89S52. Nguồn 3,3 V lấy từ ổn áp có sẵn trên bo ESP32-C3. Riêng cuộn relay lấy thẳng 12 V. AT89S52 dùng P3.0, P3.1 cho UART, P0.3, P0.4 cho I²C của OLED, P3.2 đọc DHT11 và P1.0 điều khiển relay."

**Tại sao LM7805 phải tản nhiệt?** P = (V_IN − V_OUT) × I.
- Bình thường: (12 − 0,5 − 5) × 0,18 A ≈ 1,2 W.
- Khi ESP32 phát Wi-Fi, dòng đỉnh khoảng 0,45 A: (12 − 0,5 − 5) × 0,45 ≈ 2,9 W.
- Tab LM7805 nối GND nên vít thẳng xuống vùng đồng GND, không cần đệm cách điện. Đây là số ước tính, chưa đo trên mạch.

**Tại sao relay lấy 12 V trực tiếp?** Dòng cuộn relay không đi qua LM7805, không làm sụt áp đường 5 V của vi điều khiển.

**Tại sao thạch anh 11,0592 MHz?** Timer 1 chế độ tự nạp, TH1 = 0xFD: 11,0592 MHz / 12 / 32 / 3 = 9600 baud đúng, không sai số (mục 3.3.1).

**Tại sao reset khoảng 100 ms?** R1·C2 = 10 kΩ × 10 µF = 0,1 s; khi cấp nguồn C2 nạp qua R1, giữ RST ở mức cao đủ lâu để chip reset.

**Nhấn mạnh:** "Nguồn tách hai nhánh: 5 V sạch cho vi điều khiển, 12 V riêng cho relay."

**Chuyển ý:** "AT89S52 ở 5 V, còn ESP32-C3 ở 3,3 V. Nối hai bên cần một bộ chuyển mức."

**Nếu bị hỏi "Sao I²C không dùng P3 như thường gặp?":** "Vì trên mạch in, P0.3, P0.4 nằm ngay dưới kênh B8, B7 của TXS0108E, dây ngắn và không bắt chéo. Cổng P0 cực máng hở nên có R8, R9 kéo lên 5 V."

## Slide 5: 3.2 Chuyển mức TXS0108E và ESP32-C3

**Trong báo cáo:** mục 1.7, 2.7, Bảng 2.2, 3.4.1.

**Giải thích từ khó:**
- **TXS0108E:** bộ chuyển mức 8 kênh hai chiều, tự nhận chiều truyền; phía A 3,3 V, phía B 5 V.
- **OE (Output Enable):** OE thấp thì mọi kênh ở trạng thái trở kháng cao (như ngắt kết nối).
- **GPIO:** chân vào/ra đa dụng; ESP32-C3 gán được UART lên hầu hết các chân.

**Lời nói:** "Kênh 1 nối P3.1 của AT89S52 sang GPIO3, là chân nhận của ESP32. Kênh 2 nối GPIO4 sang P3.0. Kênh 7 và 8 đưa I²C sang OLED chạy 3,3 V. Chân OE nối GPIO10, có điện trở 100 kilô-ôm kéo xuống, nên lúc khởi động bộ chuyển mức tắt; sau 100 ms ESP32 mới bật."

**Tại sao bật OE chậm 100 ms?** Lúc vừa cấp nguồn, hai phía 3,3 V và 5 V chưa ổn định, chân ESP32 chưa được cấu hình. Giữ OE thấp tránh xung rác lên UART và I²C. Hệ quả: OLED có thể khởi tạo lỗi lần đầu, nên firmware AT89S52 thử khởi tạo lại ở các lần vẽ sau (mục 3.3.6).

**Tại sao chọn kênh như vậy?** Kênh B1, B2 nằm ngay trên chân 11, 10 (P3.1, P3.0) của AT89S52; GPIO3, GPIO4 gán sao cho hai đường lên ESP32 không bắt chéo. UART không chuyển sang P0 được vì UART phần cứng của AT89S52 chỉ ở P3.0, P3.1.

**OLED và DHT11 (nói khi bị hỏi):** OLED 0,96 inch SSD1315, địa chỉ 0x3C, cấp 3,3 V. DHT11 một dây, R2 4,7 kΩ kéo lên, đặt ở mép phải mạch, xa LM7805 và ESP32 để nhiệt của hai linh kiện này không làm sai số đo.

**Nhấn mạnh:** "Chân được chọn theo mạch in, không phải ngược lại."

**Chuyển ý:** "Ngoài truyền dữ liệu, AT89S52 còn đóng cắt tải qua relay."

**Nếu bị hỏi "Cắm USB vào ESP32 khi đang cấp 12 V được không?":** "Không nên, vì có thể cấp ngược nguồn giữa cổng USB và LM7805. Báo cáo ghi rõ điều này ở mục 2.7."

## Slide 6: 3.3 Khối relay cách ly quang

**Trong báo cáo:** mục 1.8, 2.8, Bảng 2.3, 3.3.5.

**Giải thích từ khó:**
- **Opto PC817:** LED hồng ngoại và phototransistor trong một vỏ, hai phía cách ly điện.
- **CTR:** tỉ lệ dòng ra phototransistor trên dòng LED.
- **Diode dập:** diode mắc ngược song song cuộn relay, hấp thụ sức điện động tự cảm khi transistor ngắt.
- **NO (thường hở):** tiếp điểm chỉ đóng khi relay có điện.

**Lời nói:** "Khi P1.0 xuống mức thấp, LED của PC817 sáng, phototransistor dẫn và cấp dòng base cho transistor C1815, transistor bão hòa và cuộn relay 12 V có điện. Relay bật khi nhiệt độ từ 32 độ trở lên và tắt khi xuống 30 độ."

**Tại sao các dòng điện như vậy?**
- Dòng LED = (5 − 1,2) / 2,2 kΩ ≈ 1,7 mA, nằm trong khả năng kéo xuống của chân AT89S52.
- Cuộn relay 12 V khoảng 30 mA; dòng base qua R5 4,7 kΩ khoảng 1–2 mA tùy CTR, đủ cho C1815 loại GR bão hòa. R7 giữ Q1 tắt chắc khi PC817 không dẫn.

**Tại sao relay không đóng nhầm khi vừa cấp nguồn?** Sau reset, các cổng AT89S52 ở mức cao, P1.0 cao thì LED tắt. Khi đọc DHT11 lỗi, firmware cũng tắt relay cho an toàn.

**Tại sao trễ 2 °C?** Nếu chỉ một ngưỡng, nhiệt độ dao động quanh ngưỡng làm relay đóng cắt liên tục. Firmware so sánh nhiệt độ ×10 với 320 và 301 bằng lệnh SUBB.

**Nhấn mạnh:** "Hai phía chung GND, nên đây là tách nguồn cho cuộn relay, không phải cách ly hoàn toàn; mạch chỉ dùng cho tải điện áp thấp."

**Chuyển ý:** "Các khối trên được vẽ thành sơ đồ nguyên lý và mạch in trên KiCad."

**Nếu bị hỏi "Web bật relay thì sao?":** "Khung R từ ESP32 đưa relay sang chế độ web và được ưu tiên; mất liên lạc với ESP32 quá khoảng 6 s thì relay về tự động (mục 3.3.5)."

## Slide 7: 3.4 Sơ đồ nguyên lý và mạch in

**Trong báo cáo:** mục 2.9, 2.10, Bảng 2.4, Hình 2.10–2.13.

**Giải thích từ khó:**
- **Nhãn net:** tên đặt cho một đường tín hiệu; hai chỗ cùng nhãn là nối với nhau, không cần vẽ dây.
- **ERC:** kiểm tra luật điện trên sơ đồ nguyên lý (chân bỏ trống, nguồn chưa nối…).
- **DRC:** kiểm tra luật thiết kế trên mạch in (khoảng cách, độ rộng đường, chân chưa nối).
- **Via:** lỗ xuyên nối đường mạch giữa hai mặt.

**Lời nói:** "Sơ đồ nguyên lý vẽ trên KiCad 10, chia chín khối; trong khối nối bằng dây, giữa các khối nối bằng nhãn net. Kiểm tra ERC không có lỗi. Mạch in hai lớp, 92,5 nhân 84,7 mi-li-mét, không dùng via, GND phủ đồng cả hai mặt. Kiểm tra DRC không lỗi, không cảnh báo. Ảnh bên phải là mạch in thật nhận từ nhà in."

**Tại sao độ rộng đường khác nhau?** Tín hiệu 0,5 mm; nguồn +5V, +3V3, GND 1,0 mm; đường 12 V và tải qua J6 2,0 mm vì mang dòng lớn hơn. Khoảng cách tối thiểu 0,5 mm cho dễ in và hàn.

**Tại sao không dùng via?** Mỗi dây đi trọn một mặt hoặc đổi mặt tại chân linh kiện xuyên lỗ, giảm chi phí và lỗi khi tự hàn.

**Tại sao +5V không phủ đồng?** Tránh chập giữa +5V và chân khác khi hàn; chỉ GND phủ hai mặt.

**Nhấn mạnh:** "Mạch in thật khớp bản thiết kế: vị trí linh kiện, chữ in và lỗ bắt vít trùng Hình 2.11."

**Chuyển ý:** "Phần cứng xong, phần mềm làm cho các khối nói chuyện với nhau."

## Slide 8: 4. Phần mềm

**Trong báo cáo:** mục 3.1–3.6, Bảng 3.1, Hình 3.1–3.3.

**Giải thích từ khó:**
- **Hợp ngữ 8051 (ASM51):** lập trình bằng lệnh máy; firmware AT89S52 khoảng 2,8 KB trong 8 KB Flash.
- **CRC-8:** mã kiểm tra lỗi 8 bit (đa thức 0x07); bên nhận tính lại, sai thì bỏ khung.
- **FreeRTOS task:** luồng chạy riêng trên ESP32, đọc UART liên tục kể cả khi vòng chính đang chờ HTTPS.
- **Widget:** một ô trên dashboard (thẻ số, biểu đồ, bảng, công tắc).

**Lời nói:** "Dữ liệu đi theo chuỗi trên slide. AT89S52 đọc DHT11 rồi gửi khung M qua UART, có mã CRC-8. ESP32-C3 kiểm tra khung, gắn giờ và gửi lên ThingsBoard qua HTTPS. Có bốn loại khung: M chở số đo, S báo trạng thái mạng, T gửi giờ, R là lệnh relay từ web. Dashboard có 14 widget."

**Cấu trúc khung:** `$<loại>,<trường…>*<CRC>\n`, 9600 8N1. Ví dụ `$M,125,1762581005,315,650,5*xx`: bản ghi 125, 31,5 °C, 65,0 %, cờ 5 = cảm biến hợp lệ + relay bật. Nhiệt độ, độ ẩm gửi dạng ×10 để AT89S52 không phải tính số thực.

**Tại sao khung M thiết kế 2 s mà đo được khoảng 3 s?** Vòng lặp 10 ms × 200 = 2 s là trễ thiết kế; thời gian đọc DHT11, xử lý khung và vẽ OLED cộng thêm vào mỗi vòng, nên trên mạch thật khung M đến ESP32 khoảng 3–4 s một lần.

**Tại sao dashboard không có số 0 giả?** Khi cảm biến lỗi, ESP32 không gửi nhiệt độ, độ ẩm, chỉ gửi `sensor_ok: false`. Ngoài ra ESP32 giữ lại số đo lệch quá 5 °C hoặc 15 %RH so với lần trước cho đến khi lần sau xác nhận, nhờ vậy điểm lạ 0,9 °C từng thấy không được gửi lên.

**Tại sao đọc DHT11 phải tắt ngắt?** Bit 0 và bit 1 phân biệt bằng độ rộng xung (26–28 µs và 70 µs); Timer 0 đo mỗi nhịp 1,085 µs. Ngắt UART chen vào sẽ làm lệch phép đo.

**Kiểm thử phần mềm:** `test_protocol.c` (CRC, khung, ngày giờ), `test_at89s52_asm_sim.py` chạy mã máy trên uCsim, `check_artifacts.py` (dashboard, HEX). Tất cả đạt.

**Nhấn mạnh:** "Mọi khung đều có CRC, và dữ liệu giả không bao giờ lẫn với số đo thật."

**Chuyển ý:** "Đó là thiết kế. Còn khi chạy trên mạch thật, kết quả như sau."

## Slide 9: 5. Kết quả trên mạch thật

**Trong báo cáo:** mục 4.1–4.4, Bảng 4.1, 4.2, Hình 3.3, 4.2–4.4.

**Lời nói:** "Mạch thật được chế tạo và chạy thử ngày 1 và 2 tháng 12. ESP32-C3 gửi dữ liệu lên ThingsBoard Cloud, máy chủ trả về HTTP 200; dashboard hiện dữ liệu thật như ảnh bên phải. UART qua bộ chuyển mức không có lỗi CRC. OLED hiện giờ Việt Nam sau khi đồng bộ NTP. Khi cảm biến chưa nối đúng, màn hình báo SENSOR ERROR và relay tắt. Trong lúc chạy thử nhóm đã phát hiện và sửa bốn lỗi firmware."

**Bốn lỗi đã sửa (nói khi bị hỏi):**
- Điểm lạ 0,9 °C trên dashboard → thêm bộ lọc ở ESP32.
- Tính lịch ở mỗi vòng làm khung M thưa còn khoảng 40 s → chỉ tính khi có giờ mới.
- OLED vẽ chậm do hàm trễ trong từng bit I²C → bỏ trễ thừa, giữ 4 lệnh NOP.
- Wi-Fi quét sót mạng thì chờ lâu → quét lại sớm.

**Chưa thử (phải nói rõ):** mạch đang chạy bằng nguồn USB của ESP32-C3, chưa cấp 12 V, nên chưa thử chống ngược cực và nhiệt LM7805. Relay đang lắp là SRD-05VDC, khác thiết kế SRD-12VDC, phải thay trước khi cấp 12 V; vì vậy chưa thử relay đóng cắt tải. Lệnh relay từ web đã tới được AT89S52 nhưng cuộn relay chưa có điện. Chưa thử mất mạng, cảnh báo trên Cloud, xuất CSV, chưa so DHT11 với nhiệt kế chuẩn.

**Nhấn mạnh:** "Luồng đo → hiển thị → Cloud đã chạy trên mạch thật; phần nguồn 12 V và relay là việc tiếp theo."

**Chuyển ý:** "Từ các kết quả này, nhóm rút ra kết luận và hướng phát triển."

**Nếu bị hỏi "Sao không cấp 12 V thử luôn?":** "Vì relay lắp nhầm loại 5 V; cuộn 5 V trên nhánh 12 V có thể cháy. Nhóm chờ thay SRD-12VDC rồi mới cấp 12 V."

## Slide 10: 6. Kết luận và hướng phát triển

**Trong báo cáo:** mục 4.5, Kết luận và hướng phát triển.

**Lời nói:** "Nhóm đã hoàn thành thiết kế phần cứng, firmware hợp ngữ cho AT89S52, firmware ESP32-C3 và dashboard 14 widget; mạch thật chạy đủ luồng đo, hiển thị và gửi lên Cloud. Hạn chế là DHT11 sai số lớn, chưa lưu bù dữ liệu khi mất mạng, và chưa thử nguồn 12 V cùng relay. Hướng phát triển là thay cảm biến chính xác hơn, lưu bù dữ liệu, cho chỉnh ngưỡng relay từ web và dùng nguồn xung. Em xin cảm ơn thầy cô và các bạn đã lắng nghe."

**Ưu điểm (nói khi bị hỏi):** phân vai rõ, mất mạng không ảnh hưởng tại chỗ; khung có CRC; OE bật theo trình tự; relay mặc định tắt khi reset và khi cảm biến lỗi; dữ liệu giả lập luôn có cờ `demo: true`.

**Tại sao đề xuất SHT31 hoặc BME280?** DHT11 chỉ đo 0–50 °C, sai số ±2 °C và ±5 %RH; hai cảm biến kia giao tiếp I²C, dùng chung bus với OLED.

**Tại sao đề xuất nguồn xung?** LM7805 tỏa khoảng 1,2–2,9 W khi cấp 12 V; nguồn xung giảm nhiệt đáng kể.

**Nhấn mạnh:** "Hệ thống đã chạy thật, và nhóm biết rõ phần nào còn phải thử."

## Câu hỏi có thể gặp

- **Sao không dùng MQTT?** HTTP POST đơn giản, mỗi bản ghi một yêu cầu, đủ với chu kỳ vài giây; ThingsBoard hỗ trợ cả hai (mục 1.10).
- **Mất mạng thì dữ liệu đi đâu?** Bản ghi gửi lỗi bị bỏ, không lưu bù; OLED báo OFFLINE, vẫn đo và điều khiển relay (mục 3.4.3).
- **Khung sai thì sao?** Bên nhận bỏ khung sai CRC, sai định dạng hoặc giá trị ngoài miền; ESP32 đếm khung lỗi in ra Serial; 6 s không có khung S thì AT89S52 coi là mất kết nối.
- **Sao viết hợp ngữ, không viết C?** Firmware từ v0.5.0 viết hợp ngữ ASM51 để hiểu sâu ở mức thanh ghi; số học 32 bit tự cài bằng dịch và trừ (mục 3.3.2).
- **Ngưỡng cảnh báo có gửi xuống mạch không?** Không. Bốn ngưỡng chỉ dùng trên nền tảng; relay theo ngưỡng 32/30 °C cố định trong firmware.
- **TXS0108E có hợp I²C không?** Mỗi kênh có điện trở kéo lên nội và mạch tăng tốc sườn, dùng được cho cực máng hở; firmware chèn 4 NOP (≈ 4,3 µs) sau mỗi lần đổi SDA để tín hiệu kịp ổn định.

## Lưu ý cho người trình bày

- Các số 1,2 W, 2,9 W, 1,7 mA, 30 mA, 1–2 mA là tính toán thiết kế, chưa đo trên mạch.
- Chu kỳ khung M: thiết kế 2 s, đo thực tế khoảng 3–4 s. Nói đúng cả hai.
- Không nói "relay đã chạy": chỉ lệnh relay từ web đã tới AT89S52; cuộn relay chưa có điện.
- Dashboard hiện ở tài khoản ThingsBoard mới (đổi 04/12/2026); ảnh trên slide chụp ngày 02/12/2026.
