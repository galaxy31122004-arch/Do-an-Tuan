# Ảnh mạch đã lắp, OLED lỗi dòng (firmware v0.4.2)

- Nguồn: người dùng gửi trong chat ngày 2026-12-02 (khoảng 18:33), không kèm lời nhắn.
- Yêu cầu: không ghi; Claude hiểu là báo lỗi hiển thị sau khi nạp AT89S52 v0.4.2.
- Đọc được: mạch đã lắp đủ AT89S52 (đế 40 chân), thạch anh 11.0592, module HW-221 (TXS0108E), ESP32-C3 SuperMini cắm USB-C, OLED 0.96", LM7805 có vít tản, relay SRD-05VDC-SL-C; module DHT11 3 chân nối dây vào J4/U5 (đèn đỏ sáng). OLED: "ENVIRONMENT MONITOR", "TEMP: 29.9 C" rõ; các dòng độ ẩm, relay, giờ chồng lên nhau, đọc được một phần "...18:33:16". R2 có dây nối; R3, R4, R7 trống.
- Chưa rõ: nguyên nhân chồng dòng (nghi I2C nhanh qua TXS0108E, chưa đo); J1/J7 chưa cấp 12 V.
