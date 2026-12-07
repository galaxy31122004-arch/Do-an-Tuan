"""Build the Do an 2 defence deck (v2.0.0 draft) with deck_kit (skill thuyet-trinh-pptx).

Run: D:/Tools/Office-PowerPoint-MCP-Server-main/.venv/Scripts/python.exe scripts/build_deck.py [out.pptx]
"""
import sys
from pathlib import Path

sys.path.insert(0, r"D:/Personal-Skills/thuyet-trinh-pptx/scripts")
from deck_kit import *  # noqa: E402,F403
from deck_kit import round_corners, shadow  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
WORK = Path(__file__).resolve().parent.parent
IMG = WORK / "images"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else WORK / "do-an-2_draft.pptx"

credits = {
    "thuc-te-mach-lap.jpg": "Mạch thật sau khi lắp ráp, nhóm chụp (báo cáo Hình 4.2).",
    "thuc-te-oled-chay.jpg": "OLED trên mạch thật sau khi đồng bộ NTP, nhóm chụp (báo cáo Hình 4.3).",
    "thuc-te-oled-sensor-error.jpg": "OLED báo lỗi cảm biến, nhóm chụp (báo cáo Hình 4.4).",
    "so-do-khoi.png": "Sơ đồ khối, nhóm vẽ (báo cáo Hình 2.1).",
    "khoi-at89s52.png": "Khối AT89S52 xuất từ KiCad (báo cáo Hình 2.3).",
    "khoi-txs-esp32.png": "Khối TXS0108E và ESP32-C3 xuất từ KiCad (báo cáo Hình 2.8).",
    "khoi-relay.png": "Khối relay xuất từ KiCad (báo cáo Hình 2.9).",
    "so-do-nguyen-ly.png": "Sơ đồ nguyên lý toàn mạch, KiCad (báo cáo Hình 2.10).",
    "pcb-3d.png": "Mạch in dựng 3D từ KiCad (báo cáo Hình 2.11).",
    "thuc-te-pcb-tran.jpg": "PCB thật chưa hàn, nhóm chụp (báo cáo Hình 2.13).",
    "dashboard-that.png": "Dashboard ThingsBoard Cloud, dữ liệu thật 02/12/2026 (báo cáo Hình 3.3).",
    "logo-khoa-ktcn-x2.png": "Logo Khoa Kỹ thuật và Công nghệ, lấy từ mẫu bìa của khoa.",
}
used = {}

prs = new_deck()

# 1. Cover ------------------------------------------------------------------
s = new_slide(prs)
block(s, MSO_SHAPE.RECTANGLE, 5.9, 0, 2.3, SLIDE_H, TEAL, name="Dai mau")
panel = block(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.4, 0.55, 6.9, 6.4, WHITE, name="The bia")
round_corners(panel, 6.9, 6.4, 0.3)
shadow(panel)
s.shapes.add_picture(str(IMG / "logo-khoa-ktcn-x2.png"), Inches(0.8), Inches(0.95), Inches(1.25), Inches(1.11))
text(s, 2.25, 0.95, 4.8, 1.11, [("TRƯỜNG ĐẠI HỌC QUY NHƠN", 16, True, NAVY),
                                ("KHOA KỸ THUẬT VÀ CÔNG NGHỆ", 16, True, NAVY)], anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.8, 2.45, 6.2, 0.5, [("BÁO CÁO ĐỒ ÁN 2", 22, True, TEAL)])
text(s, 0.8, 3.0, 6.2, 1.9, [("Thiết kế hệ thống giám sát nhiệt độ, độ ẩm sử dụng AT89S52, ESP32-C3 và nền tảng IoT",
                              28, True, BLUE)])
text(s, 0.8, 5.0, 6.2, 1.7, [("Phạm Thanh Tuấn – 4651180064", 18, True, DARK),
                             ("Nguyễn Quốc Sinh – 4651180021", 18, True, DARK),
                             ("Lớp Kỹ thuật điện tử – viễn thông K46", 16, False, DARK),
                             ("GVHD: TS. Nguyễn Đỗ Dũng", 16, False, DARK)])
st = Steps(s)
picture(s, IMG / "thuc-te-mach-lap.jpg", 7.55, 0.85, 5.3, 5.8, "Mạch thật sau khi lắp ráp đủ linh kiện và module")
st.cut(); st.apply()
used[1] = ["thuc-te-mach-lap.jpg", "logo-khoa-ktcn-x2.png"]

# 2. Problem and goals ------------------------------------------------------
s = new_slide(prs)
picture(s, IMG / "thuc-te-oled-chay.jpg", 0, 0, 4.55, SLIDE_H, "Màn OLED trên mạch thật hiển thị nhiệt độ, độ ẩm, relay và giờ",
        (0.15, 0.5), rounded=False, shaded=False)
title(s, "1. Đặt vấn đề và mục tiêu", 5.0, 7.8, PP_ALIGN.LEFT)
st = Steps(s)
for i, word in enumerate(["Không xem từ xa", "Không lưu lịch sử", "Không cảnh báo"]):
    pill(s, 5.0 + i * 2.62, 1.4, 2.45, 0.62, ORANGE, word, 18, DARK)
    st.cut()
goals = [("Đo và hiển thị", "DHT11 → OLED"), ("Gửi lên Internet", "ESP32-C3 → ThingsBoard"),
         ("Điều khiển", "Relay 32 / 30 °C"), ("Phần cứng", "KiCad, PCB 2 lớp")]
for i, (label, value) in enumerate(goals):
    x, y = 5.0 + (i % 2) * 3.98, 2.35 + (i // 2) * 1.6
    card(s, x, y, 3.78, 1.4)
    text(s, x + 0.1, y, 3.58, 1.4, [(label, 18, False, DARK), (value, 22, True, BLUE)], PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    st.cut()
card(s, 5.0, 5.75, 7.76, 1.15, NAVY, "The noi bat")
text(s, 5.2, 5.75, 7.36, 1.15, [("Đo tại chỗ, xem được từ xa", 24, True, WHITE)], PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
st.cut(); st.apply()
used[2] = ["thuc-te-oled-chay.jpg"]

# 3. Block diagram ----------------------------------------------------------
s = new_slide(prs)
title(s, "2. Sơ đồ khối")
st = Steps(s)
fitted_card(s, IMG / "so-do-khoi.png", 0.5, 1.4, 8.4, 5.4, "Sơ đồ khối hệ thống: nguồn, AT89S52, DHT11, OLED, nút, TXS0108E, ESP32-C3, relay, ThingsBoard")
st.cut()
roles = [("AT89S52", "đo · hiển thị · relay", NAVY, WHITE), ("ESP32-C3", "Wi-Fi · NTP · HTTPS", BLUE, WHITE),
         ("ThingsBoard", "lưu · dashboard · cảnh báo", TEAL, DARK)]
for i, (name, desc, fill, fg) in enumerate(roles):
    y = 1.4 + i * 1.9
    card(s, 9.2, y, 3.63, 1.6, fill, f"Vai tro {name}")
    text(s, 9.3, y, 3.43, 1.6, [(name, 26, True, fg), (desc, 18, False, fg)], PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    st.cut()
used[3] = ["so-do-khoi.png"]
st.apply()

# 4. Power and AT89S52 ------------------------------------------------------
s = new_slide(prs)
title(s, "3.1 Khối nguồn và AT89S52")
st = Steps(s)
chain(s, [("box", "12 V", "Adapter", ""), ("box", "SR360", "Chống ngược cực", ""), ("box", "LM7805", "Ổn áp 5 V", ""),
          ("box", "+5V", "AT89S52", ""), ("box", "3V3", "ESP32 · OLED", "")],
      top=1.35, size=1.25, gap=0.55, x0=0.5, label_size=15, box_text=20)
st.cut_columns()
number_card(s, 9.3, 1.35, 3.53, 1.85, "≈ 1,2 W", "LM7805 khi tải 180 mA", big_size=34)
st.cut()
fitted_card(s, IMG / "khoi-at89s52.png", 0.5, 3.55, 3.95, 3.45, "Sơ đồ nguyên lý khối AT89S52: thạch anh, reset, tụ lọc")
st.cut()
pins = [("UART", "P3.0, P3.1"), ("I²C mềm", "P0.3, P0.4"), ("DHT11", "P3.2"), ("Relay", "P1.0")]
for i, (label, value) in enumerate(pins):
    x, y = 4.75 + (i % 2) * 4.1, 3.55 + (i // 2) * 1.2
    card(s, x, y, 3.98, 1.05)
    text(s, x + 0.1, y, 3.78, 1.05, [(label, 16, False, DARK), (value, 22, True, BLUE)], PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    st.cut()
card(s, 4.75, 6.0, 8.08, 1.0, NAVY, "The noi bat")
text(s, 4.9, 6.0, 7.78, 1.0, [("Thạch anh 11,0592 MHz → baud 9600 chính xác", 20, True, WHITE)], PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
st.cut(); st.apply()
used[4] = ["khoi-at89s52.png"]

# 5. Level shifter and ESP32-C3 ---------------------------------------------
s = new_slide(prs)
title(s, "3.2 Chuyển mức TXS0108E và ESP32-C3")
st = Steps(s)
fitted_card(s, IMG / "khoi-txs-esp32.png", 0.5, 1.4, 6.6, 4.05, "Sơ đồ nguyên lý khối TXS0108E và ESP32-C3")
st.cut()
card(s, 0.5, 5.7, 6.6, 1.25, NAVY, "The noi bat")
text(s, 0.65, 5.7, 6.3, 1.25, [("Chọn kênh theo vị trí trên PCB", 22, True, WHITE), ("dây ngắn, không bắt chéo", 18, False, WHITE)],
     PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
st.cut()
timeline(s, [("A1/B1", "P3.1 → GPIO3 (ESP32 nhận)"), ("A2/B2", "GPIO4 → P3.0 (ESP32 phát)"),
             ("A7, A8", "I²C tới OLED 3,3 V"), ("OE", "GPIO10, bật sau 100 ms")],
         x=7.5, y=1.75, step=1.25, key_w=1.3, desc_w=3.55)
st.cut(); st.apply()
used[5] = ["khoi-txs-esp32.png"]

# 6. Relay ------------------------------------------------------------------
s = new_slide(prs)
title(s, "3.3 Khối relay cách ly quang")
st = Steps(s)
fitted_card(s, IMG / "khoi-relay.png", 0.5, 1.4, 8.0, 4.3, "Sơ đồ nguyên lý khối relay: PC817, C1815, relay, diode dập, J6")
st.cut()
for i, (big, desc) in enumerate([("≈ 1,7 mA", "dòng LED PC817"), ("≈ 30 mA", "cuộn relay 12 V"), ("32 / 30 °C", "relay bật / tắt")]):
    number_card(s, 8.85, 1.4 + i * 1.48, 3.98, 1.33, big, desc, big_size=30)
    st.cut()
card(s, 0.5, 6.0, 12.33, 0.95, NAVY, "The noi bat")
text(s, 0.7, 6.0, 11.93, 0.95, [("P1.0 mức thấp → relay bật  ·  reset hoặc lỗi cảm biến → relay tắt", 20, True, WHITE)],
     PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
st.cut(); st.apply()
used[6] = ["khoi-relay.png"]

# 7. Schematic and PCB ------------------------------------------------------
s = new_slide(prs)
title(s, "3.4 Sơ đồ nguyên lý và mạch in")
st = Steps(s)
fitted_card(s, IMG / "so-do-nguyen-ly.png", 0.5, 1.4, 5.0, 3.85, "Sơ đồ nguyên lý toàn mạch trên KiCad, chia 9 khối")
st.cut()
fitted_card(s, IMG / "pcb-3d.png", 5.75, 1.4, 3.6, 3.85, "Mạch in hai lớp dựng 3D từ KiCad")
st.cut()
picture(s, IMG / "thuc-te-pcb-tran.jpg", 9.6, 1.4, 3.23, 3.85, "Mạch in thật nhận từ nhà in, chưa hàn linh kiện")
st.cut()
for x, w, cap in [(0.5, 5.0, "Sơ đồ nguyên lý, 9 khối"), (5.75, 3.6, "Mạch in 3D"), (9.6, 3.23, "PCB thật")]:
    text(s, x, 5.35, w, 0.4, [(cap, 16, True, DARK)], PP_ALIGN.CENTER)
st.cut()
checks = [("ERC", "0 lỗi"), ("DRC", "0 lỗi, 0 cảnh báo"), ("Kích thước", "92,5 × 84,7 mm"), ("Mạch in", "2 lớp, không via")]
for i, (label, value) in enumerate(checks):
    x = 0.5 + i * 3.14
    card(s, x, 5.9, 2.95, 1.1)
    text(s, x + 0.08, 5.9, 2.79, 1.1, [(label, 16, False, DARK), (value, 20, True, BLUE)], PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    st.cut()
used[7] = ["so-do-nguyen-ly.png", "pcb-3d.png", "thuc-te-pcb-tran.jpg"]
st.apply()

# 8. Software ---------------------------------------------------------------
s = new_slide(prs)
title(s, "4. Phần mềm")
st = Steps(s)
chain(s, [("box", "DHT11", "Cảm biến", ""), ("box", "AT89S52", "Hợp ngữ 8051", ""), ("box", "UART", "CRC-8", ""),
          ("box", "ESP32-C3", "Wi-Fi, NTP", ""), ("box", "HTTPS", "ThingsBoard", ""),
          ("fit", IMG / "dashboard-that.png", "Dashboard", "Dashboard ThingsBoard với dữ liệu thật")],
      top=1.5, size=1.7, gap=0.3, label_size=16, box_text=20)
st.cut_columns()
for x, head, lines in [(0.5, "4 loại khung", ["M số đo · S trạng thái", "T giờ · R lệnh relay"]),
                       (6.83, "14 widget", ["số đo, biểu đồ, CSV", "cảnh báo, công tắc relay"])]:
    card(s, x, 4.35, 6.0, 2.5)
    text(s, x + 0.15, 4.35, 5.7, 2.5, [(head, 28, True, BLUE)] + [(ln, 20, False, DARK) for ln in lines],
         PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    st.cut()
used[8] = ["dashboard-that.png"]
st.apply()

# 9. Results on the real board (dark) ---------------------------------------
s = new_slide(prs)
dark_background(s)
title(s, "5. Kết quả trên mạch thật", color=WHITE)
st = Steps(s)
results = [("HTTP 200", "gửi lên ThingsBoard Cloud"), ("0 lỗi CRC", "UART qua TXS0108E"),
           ("UTC+7", "giờ NTP trên OLED"), ("4 lỗi", "firmware đã sửa khi chạy thử")]
for i, (big, desc) in enumerate(results):
    number_card(s, 0.5 + (i % 2) * 4.08, 1.4 + (i // 2) * 2.25, 3.9, 2.05, big, desc, fill=WHITE, big_size=36)
    st.cut()
pill(s, 0.5, 6.0, 7.98, 0.95, ORANGE, "Chưa thử: nguồn 12 V · relay đóng cắt tải · mất mạng · cảnh báo Cloud", 16, DARK)
st.cut()
fitted_card(s, IMG / "dashboard-that.png", 8.75, 1.4, 4.08, 2.6, "Dashboard ThingsBoard Cloud với dữ liệu thật ngày 02/12/2026", fill=WHITE)
st.cut()
picture(s, IMG / "thuc-te-oled-sensor-error.jpg", 8.75, 4.2, 4.08, 2.75, "OLED báo SENSOR ERROR khi DHT11 chưa nối đúng")
st.cut(); st.apply()
used[9] = ["dashboard-that.png", "thuc-te-oled-sensor-error.jpg"]

# 10. Conclusion ------------------------------------------------------------
s = new_slide(prs)
title(s, "6. Kết luận và hướng phát triển")
st = Steps(s)
cols = [("Đã làm được", BLUE, WHITE, ["Mạch thật chạy luồng đo → OLED → Cloud", "Firmware hợp ngữ 8051", "Dashboard 14 widget"]),
        ("Hạn chế", ORANGE, DARK, ["DHT11 sai số ±2 °C", "Chưa lưu bù khi mất mạng", "Chưa thử nguồn 12 V, relay"]),
        ("Hướng phát triển", TEAL, DARK, ["SHT31 / BME280", "Lưu bù dữ liệu", "Chỉnh ngưỡng từ web, nguồn xung"])]
for i, (head, fill, fg, lines) in enumerate(cols):
    x = 0.5 + i * 4.18
    card(s, x, 1.6, 3.97, 3.9)
    pill(s, x + 0.2, 1.8, 3.57, 0.75, fill, head, 22, fg)
    text(s, x + 0.3, 2.85, 3.37, 2.5, [("– " + ln, 22, False, DARK) for ln in lines])
    st.cut()
card(s, 0.5, 6.0, 12.33, 0.95, NAVY, "Loi cam on")
text(s, 0.7, 6.0, 11.93, 0.95, [("Em xin cảm ơn thầy cô và các bạn đã lắng nghe", 24, True, WHITE)], PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
st.cut(); st.apply()

# notes = detailed script section + image credits; fade on every slide -----
notes_from_script(prs, WORK / "KICH_BAN_THUYET_TRINH.md", {n: [IMG / f for f in fs] for n, fs in used.items()}, credits)
prs.save(OUT)
print("saved", OUT, "slides", len(prs.slides))
