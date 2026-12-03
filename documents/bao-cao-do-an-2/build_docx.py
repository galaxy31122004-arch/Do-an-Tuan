"""Assemble the report DOCX from the approved Markdown parts + QNU cover template."""
import copy, re, pathlib, shutil
import docx
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Cm, RGBColor

D = pathlib.Path(__file__).parent
TEMPLATE = pathlib.Path.home() / '.claude/skills/document-authoring/references/cover-template.docx'
OUT = D / 'drafts' / 'bao-cao-do-an-2.docx'
OUT.parent.mkdir(exist_ok=True)
PARTS = ['03-mo-dau.md', '04-chuong-1.md', '05-chuong-2.md', '06-chuong-3.md', '07-chuong-4.md', '08-ket-luan-tltk-phu-luc.md']
FIG = D / 'figures'
FIGS = {  # caption prefix -> (image, caption, width cm)
    'Hình 2.1': ('so-do-khoi.png', 'Hình 2.1. Sơ đồ khối hệ thống', 16),
    'Hình 2.2': ('khoi-nguon.png', 'Hình 2.2. Sơ đồ nguyên lý khối nguồn 12 V → 5 V', 15),
    'Hình 2.3': ('khoi-at89s52.png', 'Hình 2.3. Sơ đồ nguyên lý khối vi điều khiển AT89S52 (thạch anh, reset, tụ lọc)', 14),
    'Hình 2.4': ('khoi-isp.png', 'Hình 2.4. Cổng nạp ISP J3 cho mạch nạp Burn-E', 8),
    'Hình 2.5': ('khoi-dht11.png', 'Hình 2.5. Sơ đồ nguyên lý khối cảm biến DHT11', 8),
    'Hình 2.6': ('khoi-nut.png', 'Hình 2.6. Sơ đồ nguyên lý nút chuyển trang', 8),
    'Hình 2.7': ('khoi-oled.png', 'Hình 2.7. Sơ đồ nguyên lý khối màn hình OLED (I²C, 3,3 V)', 10),
    'Hình 2.8': ('khoi-txs-esp32.png', 'Hình 2.8. Sơ đồ nguyên lý khối chuyển mức TXS0108E và ESP32-C3', 16),
    'Hình 2.9': ('khoi-relay.png', 'Hình 2.9. Sơ đồ nguyên lý khối điều khiển relay cách ly quang PC817', 15),
    'Hình 2.10': ('so-do-nguyen-ly.png', 'Hình 2.10. Sơ đồ nguyên lý toàn mạch (KiCad)', 16),
    'Hình 2.11': ('pcb-top.png', 'Hình 2.11. Mạch in hai lớp, mặt trên (dựng 3D từ KiCad)', 14),
    'Hình 2.12': ('pcb-3d.png', 'Hình 2.12. Mạch in nhìn nghiêng (dựng 3D từ KiCad)', 15),
    'Hình 2.13': ('thuc-te-pcb-tran.jpg', 'Hình 2.13. Mạch in thực tế, mặt trên, chưa hàn linh kiện', 12),
    'Hình 3.1': ('luu-do-at89s52.png', 'Hình 3.1. Lưu đồ vòng lặp chính firmware AT89S52', 9.5),
    'Hình 3.2': ('luu-do-esp32.png', 'Hình 3.2. Lưu đồ firmware ESP32-C3', 11),
    'Hình 3.3': ('dashboard-that.png', 'Hình 3.3. Giao diện dashboard ThingsBoard Cloud với dữ liệu thật từ mạch (ngày 02/12/2026)', 16),
    'Hình 4.1': ('thuc-te-dau-nap-burn-e.jpg', 'Hình 4.1. Đầu nạp Burn-E (thứ tự chân MCLR, VDD, GND, PGD, PGC, AUX) dùng nạp AT89S52 qua cổng ISP J3', 7),
    'Hình 4.2': ('thuc-te-mach-lap.jpg', 'Hình 4.2. Mạch thực tế sau khi lắp ráp', 12),
    'Hình 4.3': ('thuc-te-oled-chay.jpg', 'Hình 4.3. OLED hiển thị nhiệt độ, độ ẩm, trạng thái relay và giờ sau khi đồng bộ NTP', 11),
    'Hình 4.4': ('thuc-te-oled-sensor-error.jpg', 'Hình 4.4. OLED báo lỗi cảm biến khi DHT11 chưa nối đúng', 11),
}
SKIP_CAPTION = ('Hình 9.9', 'Ví dụ minh họa')

doc = docx.Document(str(TEMPLATE))
FONT = 'Times New Roman'


def set_font(run, size=13, bold=None, italic=None, mono=False):
    f = run.font; f.name = 'Consolas' if mono else FONT; f.size = Pt(11 if mono else size)
    run._element.rPr.rFonts.set(qn('w:eastAsia'), f.name)
    if bold is not None: f.bold = bold
    if italic is not None: f.italic = italic
    f.color.rgb = RGBColor(0, 0, 0)


# ---- styles ----
st = doc.styles['Normal']; st.font.name = FONT; st.font.size = Pt(13)
st.element.rPr.rFonts.set(qn('w:eastAsia'), FONT)
for name, size, align in [('Heading 1', 14, WD_ALIGN_PARAGRAPH.CENTER), ('Heading 2', 13, None), ('Heading 3', 13, None)]:
    s = doc.styles[name]; s.font.name = FONT; s.font.size = Pt(size); s.font.bold = True
    s.font.italic = name == 'Heading 3'; s.font.color.rgb = RGBColor(0, 0, 0)
    rpr = s.element.get_or_add_rPr(); rf = rpr.find(qn('w:rFonts'))
    if rf is None: rf = OxmlElement('w:rFonts'); rpr.append(rf)
    for a in ('w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs'): rf.set(qn(a), FONT)
    for a in ('w:asciiTheme', 'w:hAnsiTheme', 'w:eastAsiaTheme', 'w:cstheme'):
        if rf.get(qn(a)) is not None: del rf.attrib[qn(a)]
    pf = s.paragraph_format; pf.space_before = Pt(12 if name == 'Heading 1' else 8); pf.space_after = Pt(6)
    pf.keep_with_next = True; pf.line_spacing = 1.3; pf.first_line_indent = Cm(0)
    if align is not None: pf.alignment = align
    pf.page_break_before = name == 'Heading 1'

# ---- cover ----
rep = {'[LOẠI TÀI LIỆU]': 'BÁO CÁO ĐỒ ÁN 2',
       '[TÊN/CHỦ ĐỀ]': 'THIẾT KẾ HỆ THỐNG GIÁM SÁT NHIỆT ĐỘ, ĐỘ ẨM\nSỬ DỤNG AT89S52, ESP32-C3 VÀ NỀN TẢNG IoT',
       '[HỌ VÀ TÊN]': 'Phạm Thanh Tuấn, Nguyễn Quốc Sinh', '[MÃ SỐ]': '',
       '[LỚP]': 'Kỹ thuật điện tử - viễn thông K46', '[GIẢNG VIÊN HƯỚNG DẪN]': 'TS Nguyễn Đỗ Dũng'}
for p in list(doc.paragraphs):
    if p.text.strip() == '[PHỤ ĐỀ]':
        p._element.getparent().remove(p._element); continue
    for r in p.runs:
        for a, b in rep.items():
            if a in r.text: r.text = r.text.replace(a, b)
for p in doc.sections[0].first_page_footer.paragraphs:
    for r in p.runs:
        if '[ĐỊA DANH, NĂM]' in r.text:
            r.text = r.text.replace('[ĐỊA DANH, NĂM]', 'Gia Lai, 2026'); set_font(r, 13, True)

# Info block: label column + value column on one tab stop, all lines the same style,
# set lower on the page; empty MSSV line dropped.
info = [p for p in doc.paragraphs if p.text.startswith(('Sinh viên thực hiện', 'MSSV', 'Lớp:', 'Giảng viên hướng dẫn'))]
anchor = info[0]._p
for p in info[1:]: p._p.getparent().remove(p._p)
INFO = [('Giảng viên hướng dẫn:', 'TS. Nguyễn Đỗ Dũng'), ('Sinh viên thực hiện:', 'Phạm Thanh Tuấn – 4651180064'),
        ('', 'Nguyễn Quốc Sinh – 4651180021'), ('Lớp:', 'Kỹ thuật điện tử - viễn thông K46')]
prev = anchor
for k, (lab, val) in enumerate(INFO):
    el = copy.deepcopy(anchor); prev.addnext(el); prev = el
    p = docx.text.paragraph.Paragraph(el, info[0]._parent)
    for r in list(p.runs): r._element.getparent().remove(r._element)
    pf = p.paragraph_format; pf.left_indent = Cm(2.2); pf.first_line_indent = Cm(0)
    pf.space_before = Pt(58 if k == 0 else 0); pf.space_after = Pt(6); pf.line_spacing = 1.15
    pf.tab_stops.add_tab_stop(Cm(8.0))
    r = p.add_run(f'{lab}\t{val}'); set_font(r, 13, True)
anchor.getparent().remove(anchor)
# Larger faculty logo (template 4.8 cm wide -> 6.2 cm), aspect ratio kept.
LOGO_SCALE = 6.2 / 4.8
logo = next(p for p in doc.paragraphs[:8] if p._p.findall('.//' + qn('wp:inline')))
for tag in ('wp:extent', 'a:ext'):
    for e in logo._p.iter(qn(tag)):
        e.set('cx', str(round(int(e.get('cx')) * LOGO_SCALE))); e.set('cy', str(round(int(e.get('cy')) * LOGO_SCALE)))
# Centre the logo exactly: drop text runs (a trailing space shifted it ~1.6 pt left) and
# balance the gaps above (stars line) and below (document type).
for r in list(logo.runs):
    if not r._r.findall('.//' + qn('w:drawing')) and not r.text.strip(): r._r.getparent().remove(r._r)
logo.paragraph_format.space_before = Pt(4); logo.paragraph_format.space_after = Pt(24)
# Template logo is only 352x312 px; use a 2x Lanczos + unsharp copy so print is less soft.
blip = logo._p.findall('.//' + qn('a:blip'))[0]
doc.part.related_parts[blip.get(qn('r:embed'))]._blob = (FIG / 'logo-khoa-ktcn-x2.png').read_bytes()
title = next(p for p in doc.paragraphs if p.text.startswith('THIẾT KẾ HỆ THỐNG'))
title.paragraph_format.space_after = Pt(12)
cover_last = doc.paragraphs[-1]
cover_last.add_run().add_break(WD_BREAK.PAGE)

# page number in primary footer
fp = doc.sections[0].footer.paragraphs[0] if doc.sections[0].footer.paragraphs else doc.sections[0].footer.add_paragraph()
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER


def field(par, instr):
    r = par.add_run(); set_font(r, 12)
    for kind, txt in (('begin', None), (None, instr), ('separate', None), (None, '1'), ('end', None)):
        if kind:
            e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), kind); r._element.append(e)
        elif txt == instr:
            e = OxmlElement('w:instrText'); e.set(qn('xml:space'), 'preserve'); e.text = instr; r._element.append(e)
        else:
            e = OxmlElement('w:t'); e.text = txt; r._element.append(e)


for r in list(fp.runs): r._element.getparent().remove(r._element)
field(fp, 'PAGE')


def para(text='', style=None, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=True):
    p = doc.add_paragraph(style=style)
    pf = p.paragraph_format; pf.line_spacing = 1.3; pf.space_after = Pt(4); pf.space_before = Pt(0)
    if style is None:
        pf.alignment = align
        if indent: pf.first_line_indent = Cm(1)
    if text: inline(p, text)
    return p


def inline(p, text, size=13, bold=False, italic=False):
    for tok in re.split(r'(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)', text):
        if not tok: continue
        if tok.startswith('**'): r = p.add_run(tok[2:-2]); set_font(r, size, True, italic)
        elif tok.startswith('`'): r = p.add_run(tok[1:-1]); set_font(r, size, bold, italic); r.font.name = 'Consolas'; r.font.size = Pt(size - 1)
        elif tok.startswith('*') and len(tok) > 2: r = p.add_run(tok[1:-1]); set_font(r, size, bold, True)
        else: r = p.add_run(tok); set_font(r, size, bold or None, italic or None)


def caption(text):
    p = para('', align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
    r = p.add_run(text); set_font(r, 12, None, True); p.paragraph_format.space_after = Pt(8)
    return p


def picture(img, cap, width):
    p = para('', align=WD_ALIGN_PARAGRAPH.CENTER, indent=False); p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(FIG / img), width=Cm(width))
    caption(cap + '.')


def borders(table):
    tbl = table._tbl; pr = tbl.tblPr; b = OxmlElement('w:tblBorders')
    for e in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        x = OxmlElement(f'w:{e}'); x.set(qn('w:val'), 'single'); x.set(qn('w:sz'), '4'); x.set(qn('w:color'), '000000'); b.append(x)
    pr.append(b)


def table(rows):
    cells = [[c.strip() for c in r.strip().strip('|').split('|')] for r in rows if not re.match(r'^\|[\s:|-]+\|$', r.strip())]
    n = max(len(r) for r in cells)
    t = doc.add_table(rows=len(cells), cols=n); borders(t)
    for i, r in enumerate(cells):
        for j in range(n):
            c = t.cell(i, j); c.text = ''
            p = c.paragraphs[0]; p.paragraph_format.line_spacing = 1.15; p.paragraph_format.space_after = Pt(2)
            inline(p, r[j] if j < len(r) else '', 12, bold=i == 0)
    # Column widths follow content (not equal split): weight = longest cell text, with a
    # floor so short columns such as "Dòng"/"STT" stay narrow but fit their header word.
    TEXT_W = 16.0  # cm, A4 minus 3 cm + 2 cm margins
    def plain(s): return re.sub(r'[*`]', '', s)
    longest = [max(len(plain(r[j])) if j < len(r) else 0 for r in cells) for j in range(n)]
    # short-value columns (Dòng, STT, Chân, address ranges, frame letters): centred
    short = [max((len(plain(r[j])) if j < len(r) else 0) for r in cells[1:]) <= 10 for j in range(n)]
    longest = [max(5, min(L, 45)) for L in longest]
    longest = [L ** 0.7 for L in longest]  # soften: medium columns not squeezed
    widths = [TEXT_W * L / sum(longest) for L in longest]
    widths = [max(w, 1.4) for w in widths]; k = TEXT_W / sum(widths); widths = [w * k for w in widths]
    t.autofit = False
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    # Cell padding so text does not touch the borders: 0.08 cm top/bottom, 0.15 cm left/right.
    mar = OxmlElement('w:tblCellMar')
    for side, tw in (('top', 45), ('bottom', 45), ('left', 85), ('right', 85)):
        e = OxmlElement(f'w:{side}'); e.set(qn('w:w'), str(tw)); e.set(qn('w:type'), 'dxa'); mar.append(e)
    t._tbl.tblPr.append(mar)
    for row in t.rows:
        for j, cell in enumerate(row.cells):
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if short[j]:
                for par in cell.paragraphs: par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for row in t.rows:
        for j, c in enumerate(row.cells): c.width = Cm(widths[j])
    tr = t.rows[0]._tr; trPr = tr.get_or_add_trPr(); h = OxmlElement('w:tblHeader'); h.set(qn('w:val'), 'true'); trPr.append(h)
    # Never leave the header row alone at the bottom of a page: rows never split, a short
    # table (<= 15 rows) stays on one page, a long one keeps its header with the next 2 rows.
    keep = len(cells) - 1 if len(cells) <= 15 else 3
    for i, row in enumerate(t.rows):
        cs = OxmlElement('w:cantSplit'); row._tr.get_or_add_trPr().append(cs)
        if i < keep:
            for c in row.cells:
                for p in c.paragraphs: p.paragraph_format.keep_with_next = True
    para('', indent=False).paragraph_format.space_after = Pt(2)


# ---- TOC ----
h = para('', align=WD_ALIGN_PARAGRAPH.CENTER, indent=False); r = h.add_run('MỤC LỤC'); set_font(r, 14, True)
tp = doc.add_paragraph(); field(tp, 'TOC \\o "1-3" \\h \\z \\u')
tp.runs[0]._element.findall(qn('w:t'))[0].text = 'Nhấn chuột phải → Update Field để cập nhật mục lục.'

# ---- body ----
for part in PARTS:
    lines = (D / part).read_text(encoding='utf-8').splitlines()
    i = 0; code = None; tbl = []
    while i < len(lines):
        ln = lines[i]; s = ln.strip(); i += 1
        if part == '04-chuong-1.md' and s == '---': break  # chapter-local refs merged into final list
        if code is not None:
            if s.startswith('```'):
                txt = '\n'.join(code)
                if '─►' not in txt:  # ASCII block diagram replaced by Hình 2.1
                    p = para('', align=WD_ALIGN_PARAGRAPH.LEFT, indent=False); p.paragraph_format.line_spacing = 1.0
                    for k, cl in enumerate(code):
                        r = p.add_run(cl); set_font(r, mono=True)
                        if k < len(code) - 1: r.add_break()
                code = None
            else: code.append(ln)
            continue
        if s.startswith('```'): code = []; continue
        if s.startswith('|'): tbl.append(s); continue
        if tbl: table(tbl); tbl = []
        if not s or s.startswith('>'): continue
        if s.startswith('### '): doc.add_paragraph(s[4:], style='Heading 3'); continue
        if s.startswith('## '): doc.add_paragraph(s[3:], style='Heading 2'); continue
        if s.startswith('# '): doc.add_paragraph(s[2:], style='Heading 1'); continue
        m = re.match(r'^\*(Hình \d\.\d+)\.', s)
        if m or s.startswith(SKIP_CAPTION) or s.startswith('*' + SKIP_CAPTION[1]):
            if m and m[1] in FIGS: picture(*FIGS[m[1]])
            elif s.startswith('*Ví dụ'): caption(s.strip('*'))
            continue
        m = re.match(r'^\*\*(Bảng \d\.\d\..*)\*\*$', s)
        if m:
            p = caption(m[1]); p.paragraph_format.keep_with_next = True; p.runs[0].font.italic = False; p.runs[0].font.bold = True; continue
        lvl = (len(ln) - len(ln.lstrip(' '))) // 2
        m = re.match(r'^([-+]|\d+\.) (.*)', s)
        if m:
            mark = m[1] if m[1].endswith('.') else ('-' if lvl == 0 else '+')
            p = para('', align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=False)
            p.paragraph_format.left_indent = Cm(0.75 + 0.75 * lvl); p.paragraph_format.first_line_indent = Cm(-0.5)
            inline(p, f'{mark} ' if mark in '-+' else f'{mark} '); inline(p, m[2]); continue
        if part.startswith('08') and re.match(r'^\[\d+\]', s):
            p = para(s, indent=False); p.paragraph_format.left_indent = Cm(1); p.paragraph_format.first_line_indent = Cm(-1); continue
        para(s, indent=lvl == 0)
    if tbl: table(tbl)
    if part.startswith('08'):
        pass

doc.save(str(OUT))
print('saved', OUT)
