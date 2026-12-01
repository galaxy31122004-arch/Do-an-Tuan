# Nhật ký công việc

## 2026-11-22 09:20 — Rà soát và sửa các tồn đọng PCB, firmware, báo cáo, slide

- Yêu cầu: kiểm tra vấn đề còn lại, sau đó sửa toàn bộ.
- PCB: ngắt viền in lụa U4 tại pad R8 (`sandbox/kicad/fix_u4_silk.py`). KiCad không chạy khi ghi file.
- Xuất: PDF sơ đồ nguyên lý, hình PCB, gói Gerber và file khoan tại `versions/pcb/env-monitor/v1.0.0/` (`sandbox/kicad/export_release.py`).
- Firmware ESP32 v0.2.0: chuyển sang module Wi-Fi nhiều mạng `wifi_nvs`, sinh `wifi_secrets.h` (gitignored), bỏ thông tin Wi-Fi khỏi `secrets.h`.
- Tài liệu: sửa via, DRC, Wi-Fi, trạng thái kiểm chứng trong `hardware/wiring.md`, `docs/`, README và chương 2, 3, 4 của báo cáo.
- Báo cáo: build lại bản nháp DOCX và PDF, 41 trang. Chưa đánh phiên bản, chờ người dùng duyệt.
- Slide: đồng bộ bản claude.ai lên version 9 (P1.0, GPIO10, tín hiệu 0,3 mm, hình mới). Chưa tạo bản giao PPTX.
- Kết quả: ERC 0 lỗi; DRC 0 lỗi, 0 cảnh báo, 0 chân chưa nối, 0 sai khác với sơ đồ. `tests/check_artifacts.py` PASS. PlatformIO `esp32c3` và `demo` build thành công.
- Chưa kiểm chứng: mạch thật, Wi-Fi trên ESP32 thật, gửi ThingsBoard thật, Gerber trên công cụ của nhà in.
- Điểm mở: chưa có `secrets.h` thật (host, token, root CA); không có mạng Wi-Fi 2,4 GHz đã lưu nào trong vùng phủ lúc build; chưa commit.

## 2026-11-22 11:10 — Mở KiCad để duyệt mạch, kiểm tra gói Gerber

- Yêu cầu: mở lại mạch để duyệt và xuất Gerber.
- Mở `hardware/pcb/env-monitor.kicad_pro` bằng KiCad 10.0.
- Không xuất lại: `env-monitor-gerber_v1.0.0.zip` (09:17) mới hơn `env-monitor.kicad_pcb` (09:15), bản đã giao không ghi đè.
- Gói có 10 file: F/B Cu, F/B Mask, F/B Silkscreen, Edge Cuts, file khoan, bản đồ khoan, job.
- Chưa kiểm chứng: người dùng chưa duyệt xong mạch, Gerber chưa xem trên công cụ của nhà in.
- Nếu người dùng lưu thay đổi trên PCB, phải xuất phiên bản mới v1.0.1.

## 2026-11-22 11:58 — Xuất Gerber PCB v1.0.1 sau khi người dùng sửa mạch

- Yêu cầu: kiểm tra lại mạch và xuất Gerber.
- Người dùng dời R8, R9 và xóa hai đoạn dây thừa (SDA5, RELAY) trong KiCad, bản lưu 11:57.
- Chạy `sandbox/kicad/export_release.py 1.0.1`. Lần chạy trước bị chặn do còn dây RELAY cụt.
- Kết quả: ERC 0 lỗi; DRC 0 lỗi, 0 cảnh báo, 0 chân chưa nối, 0 sai khác với sơ đồ.
- Xuất: `versions/pcb/env-monitor/v1.0.1/` (gói Gerber, file khoan, PDF sơ đồ). Cập nhật PDF sơ đồ và hình PCB trong `figures/`.
- Chưa kiểm chứng: Gerber trên công cụ của nhà in, mạch thật.
- Điểm mở: bản nháp báo cáo và slide chưa dựng lại với hình mới; dây tín hiệu SDA5, RELAY rộng 0,5 mm trong khi tài liệu ghi 0,3 mm; chưa commit.

## 2026-11-22 12:13 — Đồng bộ báo cáo và slide theo PCB v1.0.1

- Yêu cầu: cập nhật báo cáo và slide theo mạch v1.0.1, dây tín hiệu 0,5 mm.
- Đo trên `env-monitor.kicad_pcb`: tín hiệu 0,5 mm; +5V, +3V3, GND 1 mm; anode D3 1,5 mm; +12V và J6 2 mm; 0 via. Luật khoảng cách tối thiểu 0,5 mm.
- Sửa `hardware/wiring.md`, chương 2 và 4 của báo cáo, slide `nguon` và `kicad` (ảnh 3D mới).
- Báo cáo: build lại bản nháp DOCX và PDF, 41 trang; không còn 0,3 mm, 0,35 mm, 0,25 mm.
- Slide: đăng bản claude.ai version 10.
- `tests/check_artifacts.py` PASS.
- Chưa kiểm chứng: chưa xem lại bố cục slide sau khi đăng, Gerber trên công cụ của nhà in, mạch thật.
- Điểm mở: báo cáo và slide chưa đánh phiên bản, chờ người dùng duyệt; chưa commit.

## 2026-11-22 12:25 — Commit và push nhánh release/pcb-v1.0.1

- Yêu cầu: commit và push.
- Tạo nhánh `release/pcb-v1.0.1`, commit `e3dd015` (37 file), push lên `origin`. Nhánh gồm cả commit `4a8ccca` trước đó chưa push.
- Quét file đã stage: không có `wifi_secrets.h`, `secrets.h`, `.bin`, `.elf`; các mẫu mật khẩu, token chỉ là giá trị mẫu.
- Điểm mở: `main` chưa được merge; báo cáo và slide chưa đánh phiên bản.

## 2026-12-01 19:34 — Lưu ảnh đầu nạp Burn-E
- Yêu cầu: hỏi chân đầu nạp trong ảnh tương ứng chân nào.
- Thực hiện: lưu ảnh và ghi chú vào documents/sources/burn-e/; đối chiếu hardware/wiring.md mục 6.
- Chưa kiểm chứng: màu dây, chưa thử nạp.

## 2026-12-01 20:16 — Nạp AT89S52 (chưa đạt), bắt đầu nạp ESP32
- Yêu cầu: nạp AT89S52 bằng Burn-E; sau đó người dùng đề nghị nạp ESP32 trước để có log.
- Thực hiện: mở lại Burn-E 9.00.88, nhập environment-monitor.hex v0.2.0, Detect ra AT89S52, Program All (xóa + ghi) 1 lần, lúc COM16 không có mặt.
- Kết quả: verify LỖI tại 0x000112. Đọc lại 2 lần giống nhau: 123/7486 byte sai, đều là bit cần 0 còn 1. Đã thử Speed 5/5 chỉ để đọc, trả về 1/5; lần ghi 2 tự dừng trước khi ghi vì kiểm tra an toàn không đạt.
- ESP32: đang chạy bước đọc mạng WiFi từ board (COM16), chưa có kết quả; chưa build, chưa nạp.
- Chưa kiểm chứng: điện áp VCC khi ghi; nguyên nhân ghi thiếu.

## 2026-12-01 20:30 — Nạp ESP32-C3 v0.2.0
- Yêu cầu: nạp ESP32 trước để có log.
- Thực hiện: pull WiFi từ board treo, đã dừng; sinh wifi_secrets.h; pio build + upload env esp32c3 qua COM16 (Burn-E đã rút). Sao lưu firmware cũ không thành công (lỗi đọc USB), firmware cũ đã bị ghi đè.
- Kết quả: upload đạt, hash verified; log: vào WiFi, có IP, "LIVE: waiting for AT89S52 frames".
- Chưa kiểm chứng: NTP, UART, cloud (chưa có secrets.h). AT89S52 vẫn lỗi verify.

## 2026-12-01 20:34 — Nạp lại AT89S52 lần 2 (chưa đạt)
- Yêu cầu: nạp lại sau khi người dùng báo "r" (ESP32 không có trên USB; không có số đo VCC).
- Thực hiện: Burn-E Speed 1/5, Detect AT89S52, Program All 1 lần với HEX v0.2.0, Read All và so với HEX.
- Kết quả: verify LỖI tại 0x00014F; 13 byte sai (lần 1: 123), không trùng địa chỉ nào, đều là bit 0 còn 1.
- Chưa kiểm chứng: VCC, thạch anh, tụ C1, OLED/ESP32 đã nhấc khỏi đế chưa.

## 2026-12-01 20:38 — Nạp lại AT89S52 lần 3 (chưa đạt)
- Yêu cầu: "tháo r thử lại đi".
- Thực hiện: Program All 1 lần (Speed 1/5), đọc lại và so với HEX.
- Kết quả: verify LỖI tại 0x000034; 69 byte sai (lần 1: 123, lần 2: 13), đều 0 thành 1.
- Chưa kiểm chứng: VCC, thạch anh, tiếp xúc; nguyên nhân chưa xác định.

## 2026-12-01 20:42 — Nạp lại AT89S52 lần 4
- Yêu cầu: thử lại lần cuối.
- Kết quả: lần Detect đầu không thấy chip (ID FFFFFF), không ghi. Các lần thử tiếp (tối đa 5), lượt cuối:
  - detect 0.3 'No AT89S device detected. ID: 0'
  - detect 5.5 'Detected a AT89S52.'
  - program 0.2 'Hex file sucessfully imported.'
  - program 0.4 'Erasing device...'
  - program 1.5 'Erasing device...Complete. Writing device:\nFlash... '
  - program 9.4 'Verifying Device:\nProgram Memory... '
  - program 9.9 'Programming failed at Program Memory address\n0x000024'
  - mismatch now 73 before 69 same addr 0 0->1 73 1->0 0
- Chưa kiểm chứng: VCC, tiếp xúc, chip khác.

## 2026-12-01 20:44 — Xem ảnh Burn-E cắm thẳng J3
- Yêu cầu: hỏi dây nạp đủ ngắn chưa.
- Thực hiện: lưu ảnh và ghi chú; đối chiếu J3/K1 với env-monitor.kicad_pcb (chỉ đọc).
- Kết quả: chiều J3 khớp theo ảnh; phát hiện relay 5 V thay cho 12 V.
- Chưa kiểm chứng: điện áp, C1, EA.

## 2026-12-01 20:52 — Nạp lại AT89S52 lần 5
- Yêu cầu: thử lại. Kết quả lượt cuối:
  - detect 0.3 'Detected a AT89S52.'
  - program 0.2 'Hex file sucessfully imported.'
  - program 0.4 'Erasing device...'
  - program 1.5 'Erasing device...Complete. Writing device:\nFlash... '
  - program 9.5 'Verifying Device:\nProgram Memory... '
  - program 10.0 'Programming failed at Program Memory address\n0x000119'
  - mismatch now 349 before 73 same addr 3 0->1 307 1->0 176
- Chưa kiểm chứng: VCC, C1.

## 2026-12-01 20:59 — Đọc lại rồi nạp AT89S52 lần 6
- Yêu cầu: "lại". Đọc 2 lần trước khi ghi, ghi 1 lần nếu nhận chip, đọc 2 lần sau khi ghi. Kết quả:
  - detect 0.4 'Detected a AT89S52.'
  - old-read mismatch 349 0->1 307 1->0 176
  - pre1 mismatch 349 0->1 307 1->0 176
  - pre2 mismatch 349 0->1 307 1->0 176
  - old/pre1 differ 0 pre1/pre2 differ 0
  - detect 0.3 'Detected a AT89S52.'
  - program 0.2 'Hex file sucessfully imported.'
  - program 0.4 'Erasing device...'
  - program 1.5 'Erasing device...Complete. Writing device:\nFlash... '
  - program 9.4 'Verifying Device:\nProgram Memory... '
  - program 10.2 'Programming failed at Program Memory address\n0x000732'
  - post1 mismatch 5 0->1 5 1->0 0
  - post2 mismatch 5 0->1 5 1->0 0
  - post1/post2 differ 0

## 2026-12-01 21:09 — Nạp AT89S52 lần 7
- Yêu cầu: "lại đi". Kết quả:
  - detect 0.3 'Detected a AT89S52.'
  - old-read mismatch 5 0->1 5 1->0 0
  - pre1 mismatch 7437 0->1 7437 1->0 0
  - pre2 mismatch 7437 0->1 7437 1->0 0
  - old/pre1 differ 7437 pre1/pre2 differ 0
  - detect 0.3 'Detected a AT89S52.'
  - program 0.2 'Hex file sucessfully imported.'
  - program 0.4 'Erasing device...'
  - program 1.5 'Erasing device...Complete. Writing device:\nFlash... '
  - program 9.5 'Verifying Device:\nProgram Memory... '
  - program 10.0 'Programming failed at Program Memory address\n0x000263'
  - post1 mismatch 9 0->1 9 1->0 0
  - post2 mismatch 9 0->1 9 1->0 0
  - post1/post2 differ 0

## 2026-12-01 21:10 — Nạp lại HEX v0.2.0 vào bộ đệm Burn-E
- Yêu cầu: người dùng hỏi vì sao tự Program thì bình thường. Đọc trạng thái, nhập lại HEX vào bộ đệm; không ghi chip.
  - Đính chính: lúc nhập HEX, Burn-E đang ở trạng thái "Writing device" (lệnh ghi không do AI chạy), bộ đệm là "Read from AT89S52" (bản đọc lại có lỗi từ lần 7). AI không kiểm tra trạng thái bận trước khi nhập; nội dung chip hiện chưa rõ.

## 2026-12-01 21:17 — Đọc log ESP32 sau khi cắm mạch
- Người dùng báo Verify AT89S52 đạt (bấm tay; AI không tự kiểm chứng ô Source). Đọc COM16 45 giây: boot, vào WiFi, "waiting for AT89S52 frames"; Burn-E không cắm. Việc mở cổng làm board reset.
- Chưa kiểm chứng: UART, NTP, OLED, DHT11, cloud (chưa có secrets.h).

## 2026-12-01 21:18 — Ảnh OLED chạy trên mạch thật
- OLED hiển thị, giờ 21:18:09 ngày 2026-12-01, SENSOR ERROR, relay OFF. Lưu ảnh và ghi chú ở documents/sources/lap-mach/.
- Chưa kiểm chứng: R2 (nghi nối tắt), DHT11, UART AT89S52→ESP32, cloud.

## 2026-12-01 21:22 — Xác định cảm biến là module DHT11 3 chân
- Theo ảnh đơn hàng: module DHT11 3 chân, không phải DHT11 rời. Ghi chú ở documents/sources/lap-mach/ (không lưu ảnh vì có thông tin cá nhân).
- Chưa kiểm chứng: thứ tự chân và điện trở kéo lên của module.

## 2026-12-01 21:28 — Phân tích TEMP 00.4 trên mạch thật
- OLED: TEMP 00.4 C, HUM 000.0, TIME NOT SYNCED; lưu ảnh ở documents/sources/lap-mach/oled-temp-00-4.jpg.
- Đối chiếu bản đọc lần 7 (9 byte sai) với main.rst: 0x0E0E (lcall __mulint trong dht_read) 12 thành 92. Suy luận: chip chứa bản lỗi nạp từ bộ đệm "Read from AT89S52".
- Chưa kiểm chứng: chưa đọc lại chip.

## 2026-12-01 21:31 — OLED tắt sau khi nạp tay
- Ảnh Burn-E: Source "None (Empty/Erased)", bộ đệm toàn FF (phần nhìn thấy), "Verification Successful", Speed 5/5; COM16 và Burn-E cùng có mặt trên USB. Chỉ xem, không bấm.
- Suy luận: chip đang trống; Verify so với bộ đệm rỗng.

## 2026-12-01 21:33 — Chuẩn bị Burn-E cho người dùng nạp tay
- Bộ đệm vẫn rỗng sau lần nạp tay. AI đặt Speed 1/5, tắt Clear Buffer When Erase, nhập HEX v0.2.0 vào bộ đệm; không ghi/xóa chip.
  - Đính chính: lần chạy đầu tự dừng, chưa đổi gì; lần chạy lại ngay sau đó mới thực hiện các thao tác trên (xem kết quả chụp màn hình).

## 2026-12-01 21:36 — So nội dung chip (người dùng tự đọc) với HEX v0.2.0
- status 'Reading device:\nProgram Memory... Config... Done.' ['Read from AT89S52']
- MISMATCH 0 bytes read 8193
- Không ghi chip; đã nhập lại HEX vào bộ đệm nếu so sánh chạy xong.

## 2026-12-01 21:36 — Mạch chạy: OLED có số đo và giờ
- Chip khớp HEX v0.2.0 100%. OLED: 29.9 C, 78.0 %, RELAY OFF, 2026-12-01 21:36:08. Lưu ảnh oled-chay-dung.jpg.
- Chưa kiểm chứng: độ chính xác, UART AT89S52 → ESP32, cloud, relay, nút trang, nguồn 12 V.
