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

## 2026-12-01 21:38 — Commit và chuẩn bị ThingsBoard
- Commit 769f06e trên nhánh docs/lap-mach-that (chưa push). Tạo secrets.h (ngoài git) với ISRG Root X1; host và token còn là giá trị mẫu.
- Chưa kiểm chứng: cloud, UART AT89S52 → ESP32.

## 2026-12-01 21:44 — Tạo device ThingsBoard
- Yêu cầu: người dùng bảo làm giúp, đã đăng nhập. Tạo device ENV-MONITOR-01 trên thingsboard.cloud (profile default); điền IOT_ORIGIN trong secrets.h. Token do người dùng tự dán.
- Đã import dashboard/environment-monitor.json lên thingsboard.cloud ("ENV Monitor — AT89S52 + ESP32-C3"). Chưa có token trong secrets.h, chưa nạp ESP32, chưa có dữ liệu thật.

## 2026-12-01 21:53 — Nạp ESP32 có cấu hình cloud, gửi được ThingsBoard
- Người dùng tự lưu token bằng D:/Downloads/t.ps1. Build + upload esp32c3 đạt, hash verified.
- Log 21:52:00–21:53:10: 7 lần HTTP 200, 1 lần HTTP -11 (seq 91), UART errors=0; seq tăng, xác nhận UART AT89S52 → ESP32.
- Chưa kiểm chứng: chạy lâu, relay, nút trang, 12 V, alarm rule, độ chính xác DHT11.

## 2026-12-01 22:03 — v0.3.0: công tắc relay trên web
- Yêu cầu: thêm công tắc relay trên web. Tạo firmware/v0.3.0 (AT89S52 + ESP32), thêm 2 widget dashboard, frame R, test mô phỏng.
- Kiểm tra: mô phỏng AT89S52 đạt (stack 0xf2), test giao thức đạt (sửa ca cờ 7 lỗi thời), check_artifacts đạt, ESP32 build + nạp COM16 đạt, telemetry HTTP 200. Import dashboard lần 2 trên thingsboard.cloud; bấm thử 2 công tắc rồi trả về AUTO/OFF (xem log ESP32).
- Chưa kiểm chứng: AT89S52 v0.3.0 chưa nạp; relay thật, OLED WEB, mất mạng về tự động trên mạch.

## 2026-12-02 — Thay AT89S52 sau khi chip cũ mất Detect
- Yêu cầu: chip cũ không Detect được (ID FFFFFF) sau một lần nạp lỗi giữa chừng.
- Thực hiện: người dùng cắm một AT89S52 khác vào cùng mạch và nạp bằng Burn-E.
- Kết quả: chip mới nhận và nạp bình thường, vậy lỗi nằm ở chip cũ, không phải ở mạch hay Burn-E. Nguyên nhân chip cũ hỏng chưa xác định.
- Chưa kiểm tra: HEX đã nạp có phải v0.3.0 (`02 00 6D 32`) không, OLED "WEB" và công tắc relay trên web với chip mới.

## 2026-12-02 — Nạp v0.3.0 vào AT89S52 mới
- Lần nạp đầu của chip mới dùng bộ đệm đọc từ chip (toàn FF), nên chip vẫn trống và OLED tối.
- Claude nạp HEX v0.3.0 vào bộ đệm Burn-E (dòng 0000 = `02 00 6D 32`), tắt Clear Buffer When Erase, đặt Speed 1/5 khi Burn-E đang rút.
- Người dùng tự bấm Program All. Kết quả: OLED sáng (theo người dùng báo).
- Chưa kiểm tra: công tắc relay trên web với chip mới, chữ "WEB" trên OLED, phần cứng relay.

## 2026-12-02 17:50 — Đồ thị dạng đường, lọc số đo lạ, gửi nhanh hơn
- Yêu cầu: đồ thị chấm rời khó xem, độ trễ cao, có điểm 0 độ, relay không bật.
- Dữ liệu ThingsBoard (đọc qua API trong trình duyệt): có một điểm 0.9 °C lúc 17:29:54 giữa các điểm khoảng 30 °C. `relay_manual` vẫn false (Manual control chưa bật), relay ở chế độ tự động và `relay`=true từ 17:38:45 khi nhiệt độ đạt 32.4 °C.
- Dashboard `1f484d40-…` (bản có công tắc): đổi hai đồ thị sang đường liền làm mượt, bỏ chấm; cửa sổ thời gian thực 15 phút. `dashboard/generate.py` sửa tương ứng, đã sinh lại `environment-monitor.json`; `check_artifacts.py` PASS.
- ESP32 v0.3.0 (chưa phát hành, sửa tại chỗ): `SEND_INTERVAL_MS` 10000 → 2000 (gửi mỗi khung mới, khoảng 3 s); thêm `plausible()` giữ lại số đo nhảy quá 5 °C hoặc 15 %RH, và số đo đầu tiên sau khởi động, cho tới khi số đo kế tiếp xác nhận. Build thành công; nạp thất bại vì COM16 biến mất (ESP32 đã bị rút).
- Chưa kiểm tra: nạp ESP32, giao diện đồ thị mới (trang dashboard tải mãi chưa xong khi chụp), relay vật lý (cuộn relay cần nguồn +12V theo thiết kế).

## 2026-12-02 17:58 — AT89S52 v0.3.0: relay theo lệnh web ngay, đồng hồ cập nhật mỗi giây
- Yêu cầu: độ trễ AT89S52 lớn.
- `firmware/v0.3.0/at89s52/main.c` (chưa phát hành, sửa tại chỗ): quyết định relay (auto/web) áp dụng mỗi vòng lặp 10 ms thay vì chỉ ở lần đọc DHT11 (khoảng 3 s); giữa hai lần đọc chỉ vẽ lại dòng giờ khi giây đổi; thêm `to_screen_time()`/`clock_text()` (reentrant) để không nhân đôi code inline của lịch.
- Build: ROM 7495/8192 byte; HEX dòng 0000 = `02 00 6C 32`. `test_at89s52_sim.py` PASS (stack peak 0xF4 = đúng giới hạn kiểm thử), `check_artifacts.py` PASS.
- Claude nạp HEX mới vào bộ đệm Burn-E (Clear Buffer tắt, Speed 1/5); chưa ghi vào chip.
- Chưa kiểm tra: nạp chip, chạy trên phần cứng, nạp ESP32 bản mới.

## 2026-12-02 18:00 — Tách bản sửa độ trễ thành firmware v0.4.0
- Yêu cầu: bản sửa phải có phiên bản mới (v0.4.0), không sửa đè v0.3.0.
- Chép `firmware/v0.3.0` → `firmware/v0.4.0` (bỏ `.pio`, `build`). Khôi phục nguồn v0.3.0 về bản gốc; đã kiểm tra bằng cách chạy lại `patch3.py` trên v0.2.0 và diff: `main.c`, `protocol.h`, `settings.h` trùng khớp, `main.cpp` chỉ khác ở lỗi `\n` đã sửa sau đó.
- HEX v0.3.0 build lại: 7683 byte, dòng 0000 `02 00 6C 32`, khác bản đã nạp hôm qua (`02 00 6D 32`). Chưa rõ nguyên nhân; bản cũ không còn lưu.
- v0.4.0: AT89S52 7495/8192 byte (`02 00 6C 32`); ESP32 build OK (Flash 72.9 %). Tests trỏ sang v0.4.0: `check_artifacts.py` PASS, `test_at89s52_sim.py` PASS (stack peak 0xF4). `firmware/README.md` thêm dòng v0.4.0, v0.3.0 ghi đóng băng; AGENTS.md thêm `firmware/v0.4.0/esp32` vào wifi-projects.
- Bộ đệm Burn-E đã nạp HEX từ `firmware/v0.4.0/...`. Chưa nạp chip và ESP32.

## 2026-12-02 18:05 — Nạp ESP32 v0.4.0; sửa vòng lặp chậm của AT89S52 v0.4.0
- ESP32 v0.4.0: pull-wifi, make-wifi-secrets, upload COM16 OK (Hash verified). Log: Wi-Fi DNT, `Relay command: OFF` (Manual control đã bật), telemetry HTTP 200, UART errors=0; "Held back reading 34.9 C 93.0 %RH" (bộ lọc hoạt động).
- Phát hiện: khung AT89S52 chỉ tới khoảng mỗi 40 s (seq 6 → 7 từ 17:56:29 đến 17:57:10). Nguyên nhân suy ra: bản v0.4.0 đầu tiên tính lịch (chia 32 bit) ở mỗi vòng 10 ms.
- Sửa `firmware/v0.4.0/at89s52/main.c` (chưa phát hành): chỉ vẽ lại dòng giờ khi có khung T mới (`clock_new`, khoảng 1 lần/giây). Build 7435 byte; sim PASS, stack peak 0xEE; check_artifacts PASS. HEX mới đã nạp vào bộ đệm Burn-E; chưa nạp chip.

## 2026-12-02 18:10 — Tách bản sửa vòng lặp chậm thành v0.4.1
- Người dùng đã nạp AT89S52 v0.4.0 (bản lỗi chậm). Để không trùng số, bản sửa chuyển sang `firmware/v0.4.1/`; `v0.4.0` trả về đúng bản đã nạp (build lại 7495 byte, khớp kích thước bản nạp) và đóng băng.
- v0.4.1: AT89S52 7435 byte; ESP32 giống hệt v0.4.0 (không cần nạp lại). Tests, `firmware/README.md`, AGENTS wifi-projects trỏ sang v0.4.1. `check_artifacts.py` PASS.
- `test_at89s52_sim.py`: phần S/T PASS, phần DHT11 lúc PASS lúc FAIL qua nhiều lần chạy, và lỗi cả với build v0.4.0 và v0.2.0 (trước đó cùng ngày PASS cả). Stack peak đổi giữa các lần chạy (0xED–0xF1). Nghi do thời gian chạy của uCsim không ổn định; chưa xác minh.
- Bộ đệm Burn-E đã nạp HEX v0.4.1; chưa nạp chip.

## 2026-12-02 18:03 — Kiểm tra v0.4.1 trên mạch
- Người dùng nạp AT89S52 v0.4.1. Log ESP32 (COM16): khung M mỗi khoảng 3–4 s (seq 9→17 từ 18:02:04 đến 18:02:30), mỗi khung được gửi lên ThingsBoard (HTTP 200), UART errors=0, `Relay command: OFF`.
- ThingsBoard lúc 18:02:35: 29.4 °C, 88 %RH, `relay_manual`=true, `relay`=false (khớp với lệnh web OFF).
- Chưa kiểm tra: gạt Relay switch sang ON, chữ WEB trên OLED, relay vật lý (chưa có 12 V).

## 2026-12-02 18:10 — v0.4.2: OLED vẽ nhanh hơn
- Yêu cầu: OLED hiển thị không tốt và rất trễ.
- Nguyên nhân suy ra từ code (chưa đo trên mạch): mỗi bit I2C gọi `delay_us(5)` ba lần, mỗi lần khoảng 25 µs vì phải cài Timer0; mỗi lần làm mới vẽ lại cả 8 dòng. Ước tính gần 1 s cho một màn hình, quét lần lượt từng dòng.
- `firmware/v0.4.2/` (chép từ v0.4.1): I2C bỏ delay trong bit, chỉ còn 4 NOP quanh START/STOP; `full_redraw` để dòng tiêu đề, dòng trống và chân trang chỉ vẽ khi khởi tạo hoặc đổi trang. ESP32 không đổi.
- Build 7399/8192 byte. `check_artifacts.py` PASS; `test_at89s52_sim.py` PASS cả 2 lần chạy (stack peak 0xEF). README, tests, AGENTS trỏ sang v0.4.2; v0.4.1 ghi đóng băng.
- Bộ đệm Burn-E đã nạp HEX v0.4.2. Chưa nạp chip; chưa đo tốc độ I2C thật (dây dài hoặc điện dung lớn có thể cần chậm lại).

## 2026-12-02 18:15 — v0.4.2 trên mạch thật
- Người dùng nạp AT89S52 v0.4.2 và báo OLED "nhanh hơn hẳn" (quan sát bằng mắt, chưa đo thời gian).
- Chưa kiểm tra: gạt Relay switch ON và chữ WEB trên OLED, relay vật lý (chưa có 12 V), chạy dài.

## 2026-12-02 18:13 — v0.4.3: ESP32 kết nối Wi-Fi lại nhanh hơn
- Yêu cầu: cắm ESP32 nhưng OLED chưa có giờ.
- Log 18:10:48: "[wifi] no known network in range" → mở portal; module chỉ thử lại sau 5 phút nên không có NTP/giờ. Sau khi khởi động lại (mở cổng COM) thì kết nối DNT được.
- Skill `esp32-wifi-provisioning` (`templates/arduino/wifi_nvs.cpp`, SKILL.md): quét tối đa 3 lần; không thấy mạng nào thì vẫn thử mạng kết nối được lần trước; khi đang mở portal và không ai vào, thử lại mỗi 30 s (trước 5 phút).
- `firmware/v0.4.3/` (chép từ v0.4.2, thay `wifi_nvs.cpp` bằng template mới; AT89S52 không đổi). check_artifacts PASS. Nạp ESP32 COM16 OK: 18:12:26 kết nối DNT, telemetry HTTP 200 khoảng mỗi 3–4 s, UART errors=0.
- Chưa kiểm tra: trường hợp lần quét đầu bỏ sót mạng (chưa tái hiện được).

## 2026-12-02 18:20 — Commit firmware v0.3.0–v0.4.3
- Người dùng xác nhận OLED đã có giờ và yêu cầu commit.
- Commit `32e2499` trên nhánh `docs/lap-mach-that` (88 file): firmware v0.3.0–v0.4.3, dashboard, tests, AGENTS.md, README, work log. Đã kiểm tra không có `secrets.h`, `wifi_secrets.h`, `.pio`, `build/` trong commit. Chưa push.
- Thay đổi skill `esp32-wifi-provisioning` nằm ngoài repo này, không có trong commit.

## 2026-12-02 18:22 — Push nhánh docs/lap-mach-that
- Người dùng yêu cầu push. Push `docs/lap-mach-that` (769f06e, 32e2499 và commit ghi log này) lên origin, đặt upstream.
- Ảnh `documents/sources/burn-e/burn-e-cam-j3.jpg` (thấy chân người dùng, một góc nhà) vẫn trong lịch sử nhánh; đã nhắc trước, người dùng vẫn chọn push.

## 2026-12-02 18:25 — Merge docs/lap-mach-that vào main
- Người dùng yêu cầu merge. Fast-forward `main` 8ed66b0 → 03ded04 và push lên origin.
- Chưa làm: tag `v0.4.3`, GitHub Release kèm `.bin`, chép bản giao vào `versions/firmware/` theo AGENTS.md (máy không có `gh`; chờ người dùng xác nhận phát hành).

## 2026-12-02 18:40 — v0.4.4 (OLED lỗi dòng) và cập nhật tài liệu
- Người dùng gửi ảnh mạch: OLED v0.4.2 hiện đúng tiêu đề và TEMP 29.9 C, nhưng các dòng độ ẩm, relay và giờ chồng lên nhau. Nghi I2C quá nhanh qua TXS0108E (HW-221), cộng với việc chỉ vẽ lại các dòng thay đổi.
- `firmware/v0.4.4/` (chép từ v0.4.3): `I2C_GAP` (4 NOP, khoảng 4 µs) sau khi đổi SDA và khi SCL ở mức cao; cứ 10 lần đo gửi lại lệnh địa chỉ (0x40, 0xD3 0, 0x20 0x02, 0xA1, 0xC8) và vẽ lại toàn bộ, không tắt màn. Build 7542/8192 byte. check_artifacts PASS; sim S/T PASS, DHT/R lúc PASS lúc FAIL như các bản trước. HEX đã nạp vào bộ đệm Burn-E; chưa nạp chip. ESP32 không đổi.
- Tài liệu: README.md, docs/firmware.md (phiên bản, gửi ~3 s, bộ lọc, Wi-Fi, relay web, frame R, flags, kinh nghiệm Burn-E, OLED), docs/verification.md (mục mạch thật 2026-12-01/02), dashboard/README.md (14 widget, công tắc relay, đồ thị đường, 15 phút), hardware/wiring.md (mạch đã lắp, relay SRD-05VDC cần thay), AGENTS.md (cấu trúc firmware), firmware/README.md (dòng v0.4.4). Báo cáo Word trong `documents/bao-cao-do-an-2/` không sửa.
- Ảnh người dùng gửi trong chat (mạch đã lắp, PCB trần) chưa lưu vào `documents/sources/` vì Claude không có file ảnh trên đĩa.

## 2026-12-02 18:55 — Báo cáo: thêm hình thực tế và sơ đồ nguyên lý từng khối
- Yêu cầu: báo cáo thiếu hình thực tế, dùng ảnh người dùng vừa gửi; hỏi vì sao schematic nằm cuối.
- Lưu ảnh từ bộ nhớ tạm của phiên vào `documents/sources/lap-mach/` kèm ghi chú: `mach-lap-oled-loi-dong-v0.4.2.png`, `pcb-tran-mat-tren.png`; Claude chụp dashboard ThingsBoard Cloud dữ liệu thật → `dashboard-du-lieu-that-2026-12-02.png` (che tooltip).
- `figures/`: ảnh thực tế đã cắt/xoay (`thuc-te-*.jpg`, `dashboard-that.png`); 8 hình khối cắt từ `so-do-nguyen-ly.pdf` render 7276 px (`khoi-*.png`).
- MD: chương 2 thêm Hình 2.2–2.9 (từng khối) trong mục tương ứng, đánh số lại 2.10–2.13 (toàn mạch, PCB, PCB thật), sửa câu cổng ISP; chương 3 Hình 3.3 dashboard thật, biểu đồ dạng đường, công tắc relay; chương 4 đổi mở đầu (mạch đã chế tạo), Hình 4.1–4.4, mục 4.4 kết quả thật và hạng mục chưa làm, Bảng 4.1 chu kỳ 3 s, hạn chế. `build_docx.py`: bảng FIGS mới, regex chú thích nhận số hai chữ số.
- Build `drafts/bao-cao-do-an-2.docx` + PDF (49 trang, 20 hình). Chưa tạo phiên bản trong `versions/` (chờ người dùng duyệt).

## 2026-12-02 19:50 — Dashboard: biểu đồ ít dao động hơn
- Yêu cầu: biểu đồ nhiệt độ dao động quá nhiều (29,0–29,9 °C chiếm cả trục).
- Làm: `dashboard/generate.py` cho hai biểu đồ lịch sử dùng timewindow riêng (realtime 15 phút, aggregation AVG 30 s); sinh lại `environment-monitor.json`; cập nhật dashboard `1f484d40-…` trên ThingsBoard Cloud qua REST (HTTP 200); thêm ghi chú vào `dashboard/README.md`.
- Kết quả: tải lại dashboard, đường nhiệt độ/độ ẩm mượt hơn rõ; bảng lịch sử/CSV vẫn là số gốc.
- Chưa làm: chưa commit.

## 2026-12-02 19:55 — Commit
- Yêu cầu: "commit đi".
- Làm: commit `6655e85` trên nhánh `docs/lap-mach-that` (firmware v0.4.4, hình báo cáo, dashboard mượt hơn, tài liệu, ảnh nguồn). Đã kiểm tra chỉ có `secrets.example.h` (placeholder), không có secret thật.
- Chưa làm: chưa push; v0.4.4 chưa kiểm tra trên mạch.

## 2026-12-03 — Nạp lại ESP32 v0.4.4 cho Wi-Fi mới
- Yêu cầu: nạp lại code vì đang dùng Wi-Fi khác.
- Làm: `get-pc-wifi.ps1 -Save` (lấy mạng PC đang dùng, bản 2.4 GHz cùng SSID), `pull-wifi-from-board.ps1 -Port COM16`, `make-wifi-secrets.ps1` cho `firmware/v0.4.4/esp32` (4 mạng), `pio run -t upload` COM16: SUCCESS.
- Kết quả: serial báo NVS cập nhật 4 mạng, kết nối được mạng mới; 2 lần HTTPS đầu lỗi -1 (vừa vào mạng), sau đó `Telemetry HTTP 200`, `UART errors=0`.
- Chưa làm: chưa commit (chỉ đổi work log; `wifi_secrets.h` bị gitignore).

## 2026-12-03 13:40 — Báo cáo bỏ câu ghi chú trạng thái; firmware AT89S52 v0.5.0 bằng hợp ngữ
- Yêu cầu: bản xuất không ghi câu kiểu "chưa đo trên mạch thật", "sẽ bổ sung", "tệp đặt in phiên bản…", "chưa khảo sát giá"; bảng không để hàng tiêu đề lẻ cuối trang; chữ lưu đồ không tràn khung; AT89S52 viết bằng hợp ngữ (MCU 8051 IDE hoặc trình hợp dịch mã nguồn mở).
- Rule: `D:\Personal-Skills\document-authoring\SKILL.md` thêm 3 quy tắc (không ghi trạng thái làm việc vào bản xuất; giữ bảng/tiêu đề bảng với dữ liệu; chữ trong hình phải nằm trong khung).
- Báo cáo: bỏ các câu ghi chú ở mở đầu, chương 2, 4, kết luận; chương 3 viết lại phần AT89S52 cho hợp ngữ (Bảng 3.2 bộ nhớ, tổ chức chương trình, khung R, cờ bit 3); `build_docx.py` thêm cantSplit/keep-with-next cho bảng; lưu đồ 3.1, 3.2 vẽ lại bằng Graphviz (`figures/luu-do-*.dot`). Build `drafts/bao-cao-do-an-2.docx` + PDF, 51 trang. Chưa tạo phiên bản trong `versions/` (chờ duyệt).
- Firmware `firmware/v0.5.0/` (chép v0.4.4): `at89s52/main.asm` (cú pháp ASM51), `build.py` chuyển cú pháp sang sdas8051 rồi hợp dịch/liên kết bằng SDCC: 2825/8192 byte. `tests/test_at89s52_asm_sim.py` (uCsim) PASS 6 kịch bản: khung M `$M,1,1793500000,335,650,7*7F`, relay bật 33,5 °C, giờ OLED, khung S/trang 2, DHT11 3 bộ xung, khung R. `check_artifacts.py` trỏ v0.5.0: PASS. ESP32 không đổi so với v0.4.4. README firmware, AGENTS.md cập nhật.
- Chưa làm: chưa mở thử `main.asm` trong MCU 8051 IDE (máy chưa cài); chưa nạp chip, chưa chạy v0.5.0 trên mạch thật; chưa commit.

## 2026-12-03 13:30 — Build lại HEX v0.5.0; tải MCU 8051 IDE
- Yêu cầu: tải và build lại file hex.
- Tải `mcu8051ide-1.4.9-setup.exe` (Inno Setup, 7 840 331 byte, không ký số, SHA-256 5F5A9059…EFD8) từ SourceForge vào `D:\Downloads\mcu8051ide\`. Cài im lặng không có quyền admin: thoát mã 2; chạy với quyền admin bị chặn trong phiên. Chưa cài.
- Build lại bằng `firmware/v0.5.0/at89s52/build.ps1` (sdas8051 + sdld): `release/environment-monitor.hex` 2825/8192 byte, SHA-256 7FC45B59…0113. `check_artifacts.py` PASS; `test_at89s52_asm_sim.py` PASS 6 kịch bản.
- Chưa làm: chưa nạp chip; chưa build bằng MCU 8051 IDE.

## 2026-12-03 14:00 — Bố trí lại bìa báo cáo
- Yêu cầu: bìa bố trí chưa đẹp; chân bìa thiếu "Gia Lai" và năm.
- `build_docx.py`: chân bìa "Gia Lai, 2026"; khối thông tin hạ thấp, nhãn và giá trị thẳng cột (tab 8 cm), mỗi sinh viên một dòng, bỏ dòng MSSV trống, "TS. Nguyễn Đỗ Dũng"; tên đề tài ngắt dòng sau "ĐỘ ẨM". Build lại DOCX + PDF (51 trang), đã xem ảnh bìa.
- Skill: thêm mục bố trí bìa vào `D:\Personal-Skills\document-authoring\references\qnu-cover.md`.
- Chưa làm: MSSV chưa có nên chưa ghi; chưa tạo phiên bản trong `versions/`.

## 2026-12-03 14:10 — Thêm MSSV vào bìa
- Yêu cầu: bìa thiếu MSSV; người dùng gửi danh sách lớp `TKMTH_261116057201.pdf`.
- Lưu nguồn vào `documents/sources/thong-tin-sinh-vien/` kèm ghi chú .md. Bìa: "Phạm Thanh Tuấn – 4651180064", "Nguyễn Quốc Sinh – 4651180021" (`build_docx.py`). Build lại DOCX + PDF (51 trang), đã xem ảnh bìa.
- Chưa làm: chưa tạo phiên bản trong `versions/`; chưa commit.

## 2026-12-03 14:20 — Bìa: MSSV thành dòng riêng
- Người dùng chọn kiểu "cột MSSV riêng": dòng "MSSV:" dưới tên, hai mã thẳng cột theo thứ tự tên. Sửa `build_docx.py`, build lại DOCX + PDF.

## 2026-12-03 14:30 — Bìa: logo to hơn
- Yêu cầu: chỉnh logo to hơn. `build_docx.py` phóng logo từ 4,8 cm lên 6,2 cm (giữ tỷ lệ), khoảng cách trước khối thông tin 70 → 40 pt để bố cục vẫn cân. Build lại DOCX + PDF (51 trang), đã xem ảnh bìa.

## 2026-12-03 14:40 — Bìa: MSSV về kiểu cũ, căn logo
- Yêu cầu: để MSSV như cũ; logo căn chính giữa.
- `build_docx.py`: MSSV lại cùng dòng với tên ("Phạm Thanh Tuấn – 4651180064", "Nguyễn Quốc Sinh – 4651180021"). Đo trên PDF: tâm logo 311,9 pt, tâm khung 311,8 pt (đã giữa theo chiều ngang); chỉnh khoảng trên/dưới logo (4 pt / 11 pt) cho cân. Build lại DOCX + PDF (51 trang).

## 2026-12-03 14:50 — Bìa: giãn chữ "BÁO CÁO ĐỒ ÁN 2" khỏi logo
- Yêu cầu: chữ báo cáo đồ án hơi sát logo. `build_docx.py`: khoảng sau logo 11 → 24 pt; khoảng trước khối thông tin 70 → 58 pt để giữ cân. Build lại DOCX + PDF (51 trang), đã xem ảnh bìa.

## 2026-12-03 15:00 — Commit và push
- Yêu cầu: commit với push. Commit `64f76e4` trên `docs/lap-mach-that` (firmware v0.5.0 hợp ngữ, test mô phỏng, báo cáo, bìa, rule), push lên origin (03ded04..64f76e4, gồm cả `6655e85`, `2bd3179` trước đó chưa push).
- Không đưa vào git: `documents/sources/thong-tin-sinh-vien/TKMTH_261116057201.pdf` (danh sách cả lớp, có mã SV của người khác); chỉ commit ghi chú .md. Đã kiểm tra không có `secrets.h`, `wifi_secrets.h` trong commit.
- Dòng tiêu đề commit có ký tự BOM ở đầu (do file message ghi bằng PowerShell UTF-8); không sửa vì đã push.

## 2026-12-03 15:10 — Bỏ qua danh sách lớp trong git
- Người dùng chọn không đưa danh sách lớp lên GitHub. `.gitignore` thêm `documents/sources/thong-tin-sinh-vien/*.pdf`; file vẫn ở máy, ghi chú .md vẫn trong git.

## 2026-12-03 15:15 — Merge docs/lap-mach-that vào main
- Người dùng đồng ý merge. Fast-forward `main` 03ded04 → a5bab4a và push lên origin; nhánh và main trùng nhau.
- Chưa làm: tag `v0.5.0`, GitHub Release kèm HEX, bản giao trong `versions/firmware/` (firmware chưa chạy trên mạch thật).

## 2026-12-03 15:30 — Bỏ phần Phụ lục khỏi báo cáo
- Yêu cầu: bỏ phần phụ lục, ghi lại thành rule.
- `08-ket-luan-tltk-phu-luc.md`: xóa mục PHỤ LỤC (A bảng vật tư, B sơ đồ nguyên lý, C mã nguồn); bỏ câu dẫn "xem Phụ lục" ở Mở đầu và Chương 2; `build_docx.py` bỏ đoạn chèn bảng vật tư và sơ đồ vào phụ lục; `01-cau-truc-tong-the.md` ghi đã bỏ. Build lại DOCX + PDF: 48 trang, trang cuối là Tài liệu tham khảo, không còn chữ "Phụ lục".
- Rule: `D:\Personal-Skills\document-authoring\SKILL.md` mục 5 thêm "mặc định không làm Phụ lục".
- Chưa làm: chưa commit.

## 2026-12-03 16:00 — Báo cáo: độ rộng cột bảng, bỏ mục 2.11, logo nét hơn
- Yêu cầu: cột đầu bảng quá rộng (Bảng 3.2, 3.3); bỏ mục bảng vật tư và dự toán chi phí; logo hơi mờ; căn bảng giữa.
- `build_docx.py`: độ rộng cột theo nội dung (mũ 0,7, tổng 16 cm), cột ≤ 6 ký tự hẹp và căn giữa, bảng căn giữa trang, ô căn giữa dọc. Chương 2 bỏ mục 2.11 (BOM, chi phí), Kết luận chương thành 2.11; Mở đầu bỏ "lập bảng vật tư và dự toán chi phí".
- Logo: mẫu bìa chỉ có ảnh 352×312 px. Tìm trên trang Khoa (tải mẫu "Hướng dẫn trình bày DATN KTĐ-ĐTVT" vào `D:\Downloads\qnu-logo\`) không có bản nét hơn. Dùng bản phóng 2 lần Lanczos + làm nét `figures/logo-khoa-ktcn-x2.png`; vẫn giới hạn bởi ảnh gốc.
- Build lại DOCX + PDF: 47 trang; đã xem Bảng 3.2, 3.3, 4.1 và logo.
- Rule: skill document-authoring thêm quy tắc độ rộng cột; `qnu-cover.md` ghi giới hạn độ phân giải logo.
- Chưa làm: chưa commit.

## 2026-12-03 16:10 — Bảng: thêm khoảng đệm trong ô
- Yêu cầu: Bảng 2.1 bị sát. `build_docx.py` thêm lề trong ô cho mọi bảng (0,08 cm trên/dưới, 0,15 cm hai bên). Build lại DOCX + PDF: 48 trang; đã xem Bảng 2.1. Rule thêm vào skill document-authoring. Chưa commit.

## 2026-12-03 16:20 — Bảng: căn giữa cột giá trị ngắn
- Yêu cầu: cột "Vùng địa chỉ" (Bảng 3.2) căn giữa. `build_docx.py`: cột có mọi ô dữ liệu ≤ 10 ký tự được căn giữa (Vùng địa chỉ, Dòng, STT, Chân, Khung...). Build lại DOCX + PDF (48 trang), đã xem Bảng 3.2. Cập nhật rule trong skill. Chưa commit.

## 2026-12-03 16:40 — Merge main; duyệt báo cáo, giao v1.1.0
- Merge: fast-forward `main` lên `0ba068d` và push (không ghi log lúc đó). Personal-Skills: commit `7daf254` (ve-luu-do, rule tài liệu, bìa QNU, WiFi), push lên origin/main.
- Người dùng duyệt báo cáo hiện tại. Tạo `versions/documents/bao-cao-do-an-2/v1.1.0/` gồm `bao-cao-do-an-2_v1.1.0.docx` và `.pdf` (48 trang) chép từ `drafts/`. MINOR so với v1.0.0: sửa/bổ sung một phần nội dung (kết quả mạch thật, chương 3 hợp ngữ, bỏ phụ lục và mục chi phí, bìa, bảng).
- Chưa làm: chưa commit.

## 2026-12-04 19:21 — ESP32 chuyển sang tài khoản ThingsBoard mới
- Yêu cầu: dùng token thiết bị của tài khoản ThingsBoard khác, build lại và nạp.
- Kiểm tra token bằng GET `/api/v1/<token>/attributes` trên thingsboard.cloud: HTTP 200. Thay `IOT_TOKEN` trong `firmware/v0.5.0/esp32/include/secrets.h` (gitignore; token không ghi vào log). Máy chủ và chứng chỉ CA giữ nguyên.
- `pull-wifi-from-board.ps1 -Port COM16`, `make-wifi-secrets.ps1` (cảnh báo: lúc chạy không thấy mạng đã lưu nào gần PC). `pio run -e esp32c3 -t upload` COM16: SUCCESS, Flash 72,9 %.
- Serial: kết nối Wi-Fi đã lưu trên board, nhận khung từ AT89S52, `Telemetry HTTP 200` khoảng mỗi 3–4 s (seq 21→30), UART errors=0.
- Chưa kiểm tra: dashboard trên tài khoản mới (chưa import/chưa xem); bản AT89S52 đang chạy trên chip không đọc được từ ESP32.

## 2026-12-04 19:23 — Thêm mạng Wi-Fi điểm phát điện thoại
- Người dùng gửi mạng điểm phát điện thoại (SSID "Phạm's Galaxy S22"). `add-wifi.ps1` lưu vào `D:\Secrets\wifi-credentials.json` (mật khẩu không ghi ở đây); `make-wifi-secrets.ps1` sinh lại `wifi_secrets.h` cho `firmware/v0.5.0/esp32`; build + upload COM16: SUCCESS.
- `pull-wifi-from-board.ps1`: board có 5 mạng, gồm mạng mới. Serial: kết nối FANSON T2, `Telemetry HTTP 200`.
- Chưa kiểm tra: kết nối thật qua điểm phát (lúc nạp PC không thấy điểm phát này); tên SSID lưu đúng như người dùng gõ, dấu nháy phải khớp tên trên điện thoại.

## 2026-12-07 — Review báo cáo v1.1.0, dàn ý slide v2
- Yêu cầu: review file Word báo cáo và tạo slide.
- Đọc toàn bộ `versions/documents/bao-cao-do-an-2/v1.1.0/bao-cao-do-an-2_v1.1.0.pdf` (48 trang), đối chiếu `firmware/v0.5.0/esp32/include/settings.h`, `src/main.cpp`, `at89s52/main.asm`. Danh sách lỗi báo cho người dùng trong phiên; chưa sửa báo cáo.
- Viết dàn ý slide mới `sandbox/presentations/do-an-2/dan-y-v2.md` (10 slide, theo báo cáo v1.1.0). Chưa dựng deck, chờ người dùng duyệt dàn ý.

## 2026-12-07 17:30 — Sửa báo cáo, giao v1.1.1
- Yêu cầu: sửa các lỗi review (người dùng đồng ý).
- Sửa nguồn `documents/bao-cao-do-an-2/*.md`: chân UART mục 1.6 (RX GPIO3, TX GPIO4); P đỉnh LM7805 2,9 W; chu kỳ khung M (thiết kế 2 s, đo ~3 s); bộ lọc số đo ở 3.4.2; 14 widget; mục 2.10 thụt đúng cấp; DRC thống nhất "0 lỗi, 0 cảnh báo"; ghi chú chân Burn-E/J3; Mở đầu (mục tiêu, bố cục); Chương 4 thêm Bảng 4.2 tình trạng kiểm thử (Đạt / Chưa thử / Gián tiếp), ghi mạch chạy nguồn USB, relay lắp SRD-05VDC; Kết luận nói rõ phần chưa thử.
- Build `build_docx.py` + `update_fields.ps1`: 50 trang; đã xem trang 23, 44. Giao `versions/documents/bao-cao-do-an-2/v1.1.1/` (DOCX + PDF).
- Chưa làm: chưa commit.

## 2026-12-07 18:10 — Skill thuyet-trinh-pptx, slide Đồ án 2 v2.0.0 (nháp)
- Yêu cầu: làm slide theo phong cách `D:\Downloads\Thuyettrinhchahung` (script, phong cách, lời nói, kịch bản) và tạo skill làm giống vậy.
- Tạo `D:\Personal-Skills\thuyet-trinh-pptx\` (SKILL.md, `scripts/deck_kit.py`, `scripts/render.ps1`, `templates/` ba file .md); `setup.ps1` tạo junction cho Claude, Codex, Copilot; thêm dòng vào README của Personal-Skills.
- Nháp trong `sandbox/presentations/do-an-2/`: `NOI_DUNG.md`, `KICH_BAN_THUYET_TRINH.md`, `LOI_NOI.md`, `scripts/build_deck.py`, `images/` (chép từ figures báo cáo), `do-an-2_draft.pptx` (10 slide), `preview/` (render PowerPoint, đã xem cả 10 slide).
- Bỏ dở: deck claude.ai Slides (https://claude.ai/artifact/KwrAWQ16JBm3pGgGw74xN7, 7/10 slide) khi người dùng đổi hướng; `sandbox/presentations/do-an-2/deck-v2/`.
- Chưa làm: chưa giao vào `versions/presentations/do-an-2/` (chờ duyệt); ảnh dashboard trên slide là ngày 02/12/2026 (tài khoản ThingsBoard cũ).

## 2026-12-07 18:20 — Xóa deck claude.ai bỏ dở
- Người dùng yêu cầu xóa. Đã xóa artifact claude.ai/artifact/KwrAWQ16JBm3pGgGw74xN7 (không khôi phục được). Bản nháp HTML ở `sandbox/presentations/do-an-2/deck-v2/` giữ nguyên.

## 2026-12-07 18:45 — Thêm hiệu ứng cho slide Đồ án 2
- Yêu cầu: thêm hiệu ứng cho slide.
- `deck_kit.py`: thêm `Steps`/`animate` (hiệu ứng xuất hiện fade, tự chạy hoặc theo cú bấm), `cut_columns` cho chuỗi; bỏ `<p:bldLst/>` rỗng (PowerPoint báo file hỏng). `render.ps1` chỉ `Quit()` khi không còn file nào mở. SKILL.md cập nhật mục hiệu ứng.
- `scripts/build_deck.py` chia bước cho 10 slide; xuất `sandbox/presentations/do-an-2/do-an-2_draft-hieu-ung.pptx` (file `do-an-2_draft.pptx` đang mở trong PowerPoint nên không ghi đè). Kiểm tra qua COM: 10 slide có fade, 1–28 hiệu ứng mỗi slide; render lại, hình cuối giống bản trước.
- Sự cố: script kiểm tra COM gọi `Quit()` khi người dùng đang mở PowerPoint, đã đóng PowerPoint của người dùng (không ghi gì vào file).
- Chưa xem: chưa trình chiếu thử để xem nhịp hiệu ứng.

## 2026-12-07 19:00 — Giao slide Đồ án 2 v2.0.0
- Người dùng duyệt slide. Chép sang `versions/presentations/do-an-2/v2.0.0/`: `do-an-2_v2.0.0.pptx` (bản có hiệu ứng), `NOI_DUNG.md`, `KICH_BAN_THUYET_TRINH.md`, `LOI_NOI.md`, `scripts/` (build_deck.py + bản chép deck_kit.py), `images/`. MAJOR so với v1.1.0 vì làm lại cả bộ.
- Commit `796a8a1` (báo cáo v1.1.1), `13ced81` (slide nháp) đã push lên `docs/lap-mach-that`; Personal-Skills `1a9a9c5` (skill thuyet-trinh-pptx) đã push lên main.
- Chưa làm: ảnh dashboard tài khoản ThingsBoard mới (chờ người dùng đăng nhập).

## 2026-12-07 — Dựng lại slide có hiệu ứng để kiểm tra
- Yêu cầu: build bản có hiệu ứng để người dùng kiểm tra.
- Thực hiện: chạy `sandbox/presentations/do-an-2/scripts/build_deck.py` ra `sandbox/presentations/do-an-2/do-an-2_check-hieu-ung.pptx`; kiểm tra bằng PowerPoint COM; mở file trong PowerPoint.
- Kết quả: 10 slide, mỗi slide 1–28 hiệu ứng tự chạy nối tiếp (không cần bấm), chuyển slide fade.
- Chưa kiểm: người dùng xem trình chiếu thực tế.
