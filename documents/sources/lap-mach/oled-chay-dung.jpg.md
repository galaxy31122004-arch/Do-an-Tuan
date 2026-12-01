# Ảnh OLED hiển thị số đo và giờ

- Nguồn: người dùng chụp và gửi trong chat ngày 2026-12-01.
- Yêu cầu: kết quả sau khi nạp lại HEX v0.2.0 (người dùng không ghi thêm).
- Đọc được: "TEMP: 29.9 C / HUM: 078.0 % / RELAY: OFF / 2026-12-01 21:36:08 / BTN: CHANGE PAGE"; R3, R4, R7, C14 trống; R2 đã cắt, còn đầu dây; kẹp đỏ gần D2.
- Chưa rõ: sai số so với nhiệt ẩm kế chuẩn; kẹp đỏ nối vào đâu; UART AT89S52 → ESP32, cloud, relay.
