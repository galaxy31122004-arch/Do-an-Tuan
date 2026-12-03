# Firmware AT89S52 v0.5.0 — hợp ngữ 8051

Toàn bộ chương trình nằm trong một tệp `main.asm`, viết bằng hợp ngữ 8051 theo cú pháp ASM51 chuẩn (`ORG`, `DB`, `EQU`, `DATA`, `BIT`, `END`). Chức năng và giao thức UART giống bản C v0.4.4, nên ESP32 không phải đổi.

## Biên dịch

**Cách 1 — MCU 8051 IDE** (mã nguồn mở): tạo project cho AT89S52, thêm `main.asm`, chọn Assembler nội bộ, bấm Compile; nạp tệp `.hex` sinh ra bằng Burn-E. Keil A51 hoặc ASEM-51 cũng mở được trực tiếp tệp này.

**Cách 2 — script trong repo** (sdas8051 + sdld của SDCC, mã nguồn mở):

```powershell
powershell -ExecutionPolicy Bypass -File firmware/v0.5.0/at89s52/build.ps1
```

`build.py` chuyển các chỉ thị ASM51 sang cú pháp ASxxxx (`build/main_sdas.asm`), hợp dịch, liên kết và ghi `release/environment-monitor.hex` cùng `release/build-info.json` (mã băm nguồn và HEX). Lệnh 8051 và tên SFR/bit (`P3.2`, `TR0`...) giữ nguyên.

## Kiểm thử

```powershell
python -X utf8 tests/test_at89s52_asm_sim.py
```

Chạy trên trình mô phỏng uCsim (`s51`): vòng lặp chính gửi khung M đúng CRC, relay bật ở 33,5 °C, dòng giờ OLED (UTC+7), khung S và trang 2, giải mã DHT11 với xung 22–30/65–75 µs, khung R và các trường hợp lỗi. I²C và DHT11 ở test vòng lặp chính được thay bằng đoạn giả lập; chưa chạy trên mạch thật.

## Bố trí bộ nhớ

| Vùng | Nội dung |
|---|---|
| 00h–07h | Bank 0 (chương trình chính) |
| 08h–0Fh | Bank 1 (ngắt UART) |
| 20h–21h | Biến bit (cờ) |
| 30h–76h | Biến byte, số 32 bit kiểu little-endian, dòng chữ OLED |
| 80h–AFh | Bộ đệm nhận UART 48 byte (chỉ truy cập gián tiếp) |
| B0h–FFh | Ngăn xếp (mô phỏng: SP lớn nhất C2h) |
