# Lời nói Đồ án 2 (v2.0.0)

## Slide 1: Mở đầu

Thưa thầy cô và các bạn, nhóm em gồm Phạm Thanh Tuấn và Nguyễn Quốc Sinh, lớp Kỹ thuật điện tử – viễn thông K46, thực hiện đồ án dưới sự hướng dẫn của thầy Nguyễn Đỗ Dũng.

Đề tài của nhóm là thiết kế hệ thống giám sát nhiệt độ, độ ẩm sử dụng vi điều khiển AT89S52, module ESP32-C3 và nền tảng IoT. Ảnh bên phải là mạch thật mà nhóm đã thiết kế, đặt in và lắp ráp.

Em xin bắt đầu từ lý do nhóm chọn đề tài này.

## Slide 2: 1. Đặt vấn đề và mục tiêu

Nhiệt độ và độ ẩm là hai thông số cần theo dõi thường xuyên, trong sinh hoạt cũng như khi bảo quản nông sản hay thiết bị điện tử. Nhiệt ẩm kế thông thường chỉ cho xem số đo tại chỗ, nên có ba hạn chế như trên slide: vắng mặt thì không xem được, không lưu lại diễn biến theo thời gian, và không tự cảnh báo khi vượt ngưỡng.

Từ đó nhóm đặt ra bốn mục tiêu. Thứ nhất, đo bằng cảm biến DHT11 và hiển thị trên màn OLED. Thứ hai, gửi dữ liệu lên nền tảng ThingsBoard qua ESP32-C3 để xem từ xa, xem lịch sử và nhận cảnh báo. Thứ ba, điều khiển relay theo nhiệt độ: bật khi từ 32 độ trở lên, tắt khi xuống 30 độ, ví dụ để chạy quạt. Thứ tư, tự thiết kế sơ đồ nguyên lý và mạch in trên KiCad.

Nhóm dùng AT89S52 cho phần đo và điều khiển vì đây là vi điều khiển họ 8051 đã học, phù hợp để thực hành lập trình ở mức thanh ghi. Phần mạng giao cho ESP32-C3 vì module này có sẵn Wi-Fi. Cách chia này cũng giúp hệ thống vẫn đo và điều khiển được khi mất mạng.

Để làm được bốn việc đó, nhóm chia hệ thống thành các khối như sau.

## Slide 3: 2. Sơ đồ khối

Nhìn vào sơ đồ khối, hệ thống có ba phần chính.

AT89S52 là trung tâm tại chỗ: đọc cảm biến DHT11, hiển thị lên OLED, nhận nút nhấn đổi trang và điều khiển relay. ESP32-C3 lo phần kết nối: vào Wi-Fi, lấy giờ chuẩn qua NTP và gửi dữ liệu lên Internet qua HTTPS. ThingsBoard là nền tảng trên Internet: lưu dữ liệu theo thời gian, vẽ biểu đồ và tạo cảnh báo.

AT89S52 làm việc ở mức 5 vôn, còn ESP32-C3 ở mức 3,3 vôn, nên giữa hai bên có một bộ chuyển mức. Ngoài ra, vì ESP32 có giờ chuẩn từ NTP và gửi xuống mỗi giây, AT89S52 hiển thị được ngày giờ mà không cần thêm module đồng hồ thời gian thực.

Với cách chia này, khi mất mạng chỉ mất phần trên Cloud, còn đo, hiển thị và relay tại chỗ vẫn chạy bình thường.

Sau đây em xin đi vào từng khối, bắt đầu từ nguồn và vi điều khiển.

## Slide 4: 3.1 Khối nguồn và AT89S52

Chuỗi phía trên là đường đi của nguồn. Nguồn 12 vôn từ adapter đi qua diode Schottky SR360 để chống cắm ngược cực, rồi qua IC ổn áp LM7805 hạ xuống 5 vôn cho AT89S52. Nguồn 3,3 vôn cho OLED và bộ chuyển mức lấy từ ổn áp có sẵn trên bo ESP32-C3. Riêng cuộn relay lấy thẳng 12 vôn, nên dòng cuộn relay không đi qua LM7805 và không làm sụt áp đường 5 vôn.

LM7805 là ổn áp tuyến tính, phần áp chênh tỏa thành nhiệt. Theo tính toán, khi tải khoảng 180 mi-li-am-pe thì IC tỏa khoảng 1,2 oát, lúc ESP32 phát Wi-Fi có thể lên gần 2,9 oát. Vì vậy nhóm vít tab của LM7805 xuống vùng đồng GND trên mạch in để tản nhiệt.

Bên dưới là khối vi điều khiển. AT89S52 dùng chân P3.0 và P3.1 cho UART, P0.3 và P0.4 làm I²C bằng phần mềm cho OLED, P3.2 đọc DHT11 và P1.0 điều khiển relay. Thạch anh 11,0592 mê-ga-héc được chọn vì chia ra đúng tốc độ 9600 baud, không sai số. Mạch reset gồm điện trở 10 kilô-ôm và tụ 10 micrô-fara, giữ chân reset ở mức cao khoảng 100 mi-li-giây khi vừa cấp nguồn. Chương trình được nạp trực tiếp trên mạch qua cổng ISP bằng mạch nạp Burn-E.

AT89S52 làm việc ở 5 vôn, còn ESP32-C3 ở 3,3 vôn, nên để nối hai bên cần một bộ chuyển mức.

## Slide 5: 3.2 Chuyển mức TXS0108E và ESP32-C3

Nhóm dùng module TXS0108E, là bộ chuyển mức tám kênh hai chiều, tự nhận chiều truyền. Phía A nối 3,3 vôn của ESP32, phía B nối 5 vôn của AT89S52.

Nhìn vào các mốc bên phải: kênh 1 đưa chân phát P3.1 của AT89S52 sang GPIO3, là chân nhận của ESP32. Kênh 2 đưa chân phát GPIO4 của ESP32 về P3.0. Kênh 7 và 8 đưa hai đường I²C sang màn OLED, vì OLED chạy 3,3 vôn.

Chân OE dùng để bật tắt bộ chuyển mức, được nối với GPIO10 của ESP32 và có điện trở 100 kilô-ôm kéo xuống. Lúc vừa cấp nguồn, OE ở mức thấp nên bộ chuyển mức tắt, tránh xung rác lên đường truyền. Sau khoảng 100 mi-li-giây, khi nguồn hai phía đã ổn định, ESP32 mới bật OE lên.

Các kênh được chọn theo vị trí linh kiện trên mạch in. Kênh B1, B2 nằm ngay trên hai chân UART của AT89S52, còn I²C được đưa sang P0.3, P0.4 vì hai chân này nằm ngay dưới kênh B8, B7. Nhờ vậy đường mạch ngắn và không bắt chéo.

Ngoài truyền dữ liệu, AT89S52 còn đóng cắt tải qua relay.

## Slide 6: 3.3 Khối relay cách ly quang

Relay được điều khiển qua opto PC817. Khi P1.0 xuống mức thấp, LED trong PC817 sáng với dòng khoảng 1,7 mi-li-am-pe. Phototransistor phía bên kia dẫn, cấp dòng base cho transistor C1815, transistor bão hòa và cuộn relay 12 vôn có điện, dòng khoảng 30 mi-li-am-pe. Diode 1N4007 mắc ngược song song cuộn relay để hấp thụ sức điện động tự cảm khi transistor ngắt.

Relay bật khi nhiệt độ từ 32 độ trở lên và tắt khi xuống 30 độ. Hai ngưỡng cách nhau 2 độ để relay không đóng cắt liên tục khi nhiệt độ dao động quanh một ngưỡng.

Về an toàn, sau khi reset các chân của AT89S52 ở mức cao, nên relay không đóng nhầm khi vừa cấp nguồn. Khi đọc cảm biến lỗi, relay cũng tắt. Cần lưu ý hai phía dùng chung GND, nên đây là tách nguồn cho cuộn relay chứ không phải cách ly hoàn toàn, và mạch chỉ dùng cho tải điện áp thấp.

Các khối trên được nhóm vẽ thành sơ đồ nguyên lý và mạch in trên KiCad.

## Slide 7: 3.4 Sơ đồ nguyên lý và mạch in

Hình bên trái là sơ đồ nguyên lý toàn mạch, vẽ trên KiCad 10 và chia thành chín khối. Trong mỗi khối, linh kiện nối bằng dây; giữa các khối, tín hiệu nối bằng nhãn cùng tên. Kiểm tra luật điện ERC không có lỗi.

Hình ở giữa là mạch in hai lớp, kích thước 92,5 nhân 84,7 mi-li-mét. Mạch không dùng via, GND được phủ đồng ở cả hai mặt. Đường tín hiệu rộng 0,5 mi-li-mét, đường nguồn 5 vôn rộng 1 mi-li-mét, còn đường 12 vôn và đường tải rộng 2 mi-li-mét. Kiểm tra luật thiết kế DRC không có lỗi và không có cảnh báo.

Hình bên phải là mạch in thật nhận từ nhà in, trước khi hàn linh kiện. Vị trí linh kiện, chữ in và lỗ bắt vít trùng với bản thiết kế.

Phần cứng đã xong, tiếp theo là phần mềm làm cho các khối trao đổi với nhau.

## Slide 8: 4. Phần mềm

Dữ liệu đi theo chuỗi trên slide. AT89S52 đọc cảm biến DHT11, rồi gửi số đo qua UART cho ESP32-C3. Firmware AT89S52 được viết hoàn toàn bằng hợp ngữ, khoảng 2,8 KB. ESP32-C3 kiểm tra dữ liệu, gắn giờ, rồi gửi lên ThingsBoard qua HTTPS có kiểm tra chứng chỉ máy chủ.

Hai vi điều khiển trao đổi bằng bốn loại khung văn bản. Khung M chở số đo từ AT89S52 lên. Khung S báo trạng thái Wi-Fi và Cloud, khung T gửi giờ chuẩn, khung R là lệnh bật tắt relay từ web. Mỗi khung có mã kiểm tra CRC-8; khung sai thì bên nhận bỏ đi.

Nhóm cũng chú ý không để số liệu sai lên dashboard. Khi cảm biến lỗi, ESP32 không gửi nhiệt độ và độ ẩm mà chỉ báo cảm biến lỗi, nên nền tảng không lưu giá trị 0 giả. Số đo nhảy bất thường cũng được giữ lại cho đến khi lần đo sau xác nhận.

Dashboard trên ThingsBoard có 14 widget: thẻ số đo, biểu đồ lịch sử, bảng xuất được CSV, bốn ngưỡng cảnh báo và hai công tắc điều khiển relay từ web.

Đó là phần thiết kế. Còn khi chạy trên mạch thật, kết quả như sau.

## Slide 9: 5. Kết quả trên mạch thật

Mạch thật được chế tạo và chạy thử trong hai ngày 1 và 2 tháng 12.

Kết quả thể hiện qua bốn thẻ trên slide. ESP32-C3 gửi dữ liệu lên ThingsBoard Cloud và máy chủ trả về HTTP 200; ảnh bên phải là dashboard với dữ liệu thật ngày 2 tháng 12. Đường UART qua bộ chuyển mức không có lỗi CRC nào trong các lần theo dõi. Màn OLED hiện đúng ngày giờ Việt Nam sau khi đồng bộ NTP. Khi cảm biến chưa nối đúng, màn hình báo SENSOR ERROR và relay ở trạng thái tắt, như ảnh bên dưới. Trong quá trình chạy thử, nhóm đã phát hiện và sửa bốn lỗi firmware, ví dụ một số đo lạ 0,9 độ trên dashboard và màn hình vẽ chậm.

Nhóm cũng xin nói rõ phần chưa thử, ghi ở dòng màu cam. Mạch đang chạy bằng nguồn USB của ESP32, chưa cấp 12 vôn. Relay đang lắp là loại 5 vôn, khác thiết kế 12 vôn, nên phải thay trước khi cấp 12 vôn và thử đóng cắt tải. Lệnh relay từ web đã tới được AT89S52, nhưng cuộn relay chưa có điện. Nhóm cũng chưa thử trường hợp mất mạng và cảnh báo trên Cloud.

Từ các kết quả này, nhóm rút ra kết luận và hướng phát triển.

## Slide 10: 6. Kết luận và hướng phát triển

Về kết quả, nhóm đã hoàn thành thiết kế phần cứng, firmware hợp ngữ cho AT89S52, firmware ESP32-C3 và dashboard 14 widget. Mạch thật đã chạy đủ luồng đo, hiển thị và gửi dữ liệu lên Cloud.

Về hạn chế, cảm biến DHT11 có sai số khá lớn, khoảng 2 độ. Hệ thống chưa lưu bù dữ liệu trong lúc mất mạng. Và như em đã nói, nguồn 12 vôn và relay chưa được thử trên mạch thật.

Về hướng phát triển, nhóm đề xuất thay DHT11 bằng cảm biến chính xác hơn như SHT31 hoặc BME280, lưu tạm dữ liệu khi mất mạng để gửi bù, cho phép chỉnh ngưỡng relay từ dashboard, và thay LM7805 bằng nguồn xung để giảm tỏa nhiệt.

Em xin hết phần trình bày của nhóm, cảm ơn thầy cô và các bạn đã lắng nghe.
