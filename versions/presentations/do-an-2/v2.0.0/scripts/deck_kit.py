"""deck_kit: helpers to build a lecture-style PPTX (blue palette, Times New Roman, few words, big pictures).

Style taken from the "Truyen hinh so mat dat - Phan 3" deck (D:/Downloads/Thuyettrinhchahung, v1.1.0-v1.14.0),
which the user approved after many rounds. Import it from a project build script:

    import sys; sys.path.insert(0, r"D:/Personal-Skills/thuyet-trinh-pptx/scripts")
    from deck_kit import *
    prs = new_deck()                       # blank 16:9, or new_deck(template_pptx, keep_layout_from=3)
    s = new_slide(prs)
    title(s, "1.1 Tieu de")
    ...
    notes_from_script(prs, "KICH_BAN_THUYET_TRINH.md", {1: ["anh.jpg"]}, credits)
    prs.save(out)

Coordinates are inches on a 13.333 x 7.5 in slide. Run with the python that has python-pptx, e.g.
D:/Tools/Office-PowerPoint-MCP-Server-main/.venv/Scripts/python.exe
"""
import copy
import re
from pathlib import Path

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

# ---------- palette and type (do not change without the user's approval) ----------
BLUE = RGBColor(0x00, 0x70, 0xC0)    # titles, main accent, arrows, big numbers
NAVY = RGBColor(0x0B, 0x3C, 0x73)    # highlight card, dark result slide background
TEAL = RGBColor(0x22, 0xB8, 0xCF)    # second accent (regional / secondary items)
ORANGE = RGBColor(0xF2, 0xA3, 0x3A)  # warning / "the other thing" accent, dark text on it
DARK = RGBColor(0x26, 0x26, 0x26)    # body text
PALE = RGBColor(0xE6, 0xF1, 0xFA)    # card fill
GREY = RGBColor(0xF5, 0xF5, 0xF5)    # frame behind product shots / diagrams
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Times New Roman"
SLIDE_W, SLIDE_H = 13.333, 7.5

A = "http://schemas.openxmlformats.org/drawingml/2006/main"
P = "http://schemas.openxmlformats.org/presentationml/2006/main"

__all__ = [
    "BLUE", "NAVY", "TEAL", "ORANGE", "DARK", "PALE", "GREY", "WHITE", "FONT", "SLIDE_W", "SLIDE_H",
    "MSO_SHAPE", "PP_ALIGN", "MSO_ANCHOR", "RGBColor", "Inches", "Pt",
    "new_deck", "new_slide", "copy_slide_shapes", "drop_slides", "dark_background",
    "text", "title", "block", "card", "pill", "arrow_right", "picture", "fitted_card",
    "chain", "timeline", "number_card", "table", "fade", "set_notes", "notes_from_script",
    "kichban_sections", "to_notes", "Steps", "animate",
]


# ---------- deck / slides ----------
def new_deck(template=None):
    """Blank 16:9 deck, or a copy of a template deck (its slides stay until drop_slides)."""
    prs = Presentation(template) if template else Presentation()
    if not template:
        prs.slide_width, prs.slide_height = Inches(SLIDE_W), Inches(SLIDE_H)
    return prs


def _blank_layout(prs):
    for layout in prs.slide_layouts:
        if layout.name.lower() in ("blank", "trống"):
            return layout
    return prs.slide_layouts[len(prs.slide_layouts) - 1 if len(prs.slide_layouts) < 7 else 6]


def new_slide(prs, layout=None):
    """Add a slide and remove every placeholder (all content is drawn by the helpers)."""
    slide = prs.slides.add_slide(layout or _blank_layout(prs))
    for shape in list(slide.placeholders):
        shape._element.getparent().remove(shape._element)
    return slide


def copy_slide_shapes(src_slide, dst_slide, skip_pictures=True):
    """Copy a template slide's shapes (e.g. a section divider) onto a new slide."""
    for shape in src_slide.shapes:
        if skip_pictures and shape.shape_type == 13:
            continue
        dst_slide.shapes._spTree.append(copy.deepcopy(shape._element))


def drop_slides(prs, count):
    """Remove the first `count` slides (the template's own slides) before saving."""
    id_list = prs.slides._sldIdLst
    for sld_id in list(id_list)[:count]:
        prs.part.drop_rel(sld_id.rId)
        id_list.remove(sld_id)


def dark_background(slide, color=NAVY):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color


# ---------- text and shapes ----------
def text(slide, x, y, w, h, paragraphs, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, name=None):
    """paragraphs: list of (text, size_pt, bold, color)."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        box.name = name
    frame = box.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
    for i, (content, size, bold, color) in enumerate(paragraphs):
        para = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        para.alignment = align
        run = para.add_run()
        run.text = content
        run.font.name, run.font.size, run.font.bold = FONT, Pt(size), bold
        run.font.color.rgb = color
    return box


def title(slide, content, x=0.5, w=12.33, align=PP_ALIGN.CENTER, color=BLUE, size=32):
    """Slide title at the top, 32 pt bold blue. Left-aligned when it sits beside a full-height picture."""
    return text(slide, x, 0.42, w, 0.75, [(content, size, True, color)], align, MSO_ANCHOR.MIDDLE, "Tieu de")


def shadow(shape, blur=110000, dist=38000, alpha=26000):
    sp_pr = shape._element.spPr
    for old in sp_pr.findall(f"{{{A}}}effectLst"):
        sp_pr.remove(old)
    effect = etree.SubElement(sp_pr, f"{{{A}}}effectLst")
    outer = etree.SubElement(effect, f"{{{A}}}outerShdw", blurRad=str(blur), dist=str(dist), dir="5400000",
                             algn="t", rotWithShape="0")
    clr = etree.SubElement(outer, f"{{{A}}}srgbClr", val="000000")
    etree.SubElement(clr, f"{{{A}}}alpha", val=str(alpha))


def round_corners(shape, w, h, radius=0.14):
    geom = shape._element.spPr.find(f"{{{A}}}prstGeom")
    geom.set("prst", "roundRect")
    av = geom.find(f"{{{A}}}avLst")
    if av is None:
        av = etree.SubElement(geom, f"{{{A}}}avLst")
    for child in list(av):
        av.remove(child)
    value = int(min(50000, radius / min(w, h) * 100000))
    etree.SubElement(av, f"{{{A}}}gd", name="adj", fmla=f"val {value}")


def block(slide, kind, x, y, w, h, fill, content=None, size=20, color=WHITE, name=None, bold=True):
    """Filled shape without outline; content = str or list of lines, centred."""
    shape = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    shape.shadow.inherit = False
    if name:
        shape.name = name
    if content:
        frame = shape.text_frame
        frame.word_wrap = True
        frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        frame.margin_left = frame.margin_right = Inches(0.08)
        frame.margin_top = frame.margin_bottom = 0
        for i, line in enumerate(content if isinstance(content, list) else [content]):
            para = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
            para.alignment = PP_ALIGN.CENTER
            run = para.add_run()
            run.text = line
            run.font.name, run.font.size, run.font.bold = FONT, Pt(size), bold
            run.font.color.rgb = color
    return shape


def card(slide, x, y, w, h, fill=PALE, name="The"):
    """Pale rounded card (no text); put text() on top of it."""
    shape = block(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill, name=name)
    round_corners(shape, w, h, 0.16)
    return shape


def pill(slide, x, y, w, h, fill, content, size=20, color=WHITE):
    shape = block(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill, content, size, color, f"Nhan {content}")
    round_corners(shape, w, h, 0.14)
    return shape


def arrow_right(slide, x, y, w=0.62, h=0.38, fill=BLUE):
    return block(slide, MSO_SHAPE.RIGHT_ARROW, x, y, w, h, fill, name="Mui ten")


# ---------- pictures ----------
def picture(slide, path, x, y, w, h, alt, focus=(0.5, 0.5), rounded=True, shaded=True):
    """Fill the box by cropping (like object-fit: cover); focus picks which part stays (0..1, 0..1)."""
    path = str(path)
    with Image.open(path) as img:
        iw, ih = img.size
    pic = slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    target, source = w / h, iw / ih
    if source > target:
        cut = 1 - target / source
        pic.crop_left, pic.crop_right = cut * focus[0], cut * (1 - focus[0])
    else:
        cut = 1 - source / target
        pic.crop_top, pic.crop_bottom = cut * focus[1], cut * (1 - focus[1])
    pic._element.nvPicPr.cNvPr.set("descr", alt)
    if rounded:
        round_corners(pic, w, h)
    if shaded:
        shadow(pic)
    return pic


def fitted_card(slide, path, x, y, w, h, alt, fill=GREY, pad=0.08):
    """Whole picture inside a light rounded card (like object-fit: contain). Use for diagrams, schematics,
    screenshots and product shots: never crop a diagram."""
    frame = block(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill, name="Khung anh")
    round_corners(frame, w, h)
    shadow(frame)
    with Image.open(str(path)) as img:
        ratio = img.width / img.height
    bw, bh = w - 2 * pad, h - 2 * pad
    pw, ph = (bw, bw / ratio) if ratio > bw / bh else (bh * ratio, bh)
    pic = slide.shapes.add_picture(str(path), Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2), Inches(pw), Inches(ph))
    pic._element.nvPicPr.cNvPr.set("descr", alt)
    return pic


# ---------- composite layouts used in the reference deck ----------
def chain(slide, items, top=1.5, size=1.85, gap=0.3, x0=None, label_size=18, box_text=26):
    """Process chain: equal square tiles joined by small arrows, label under each.
    items: list of (kind, value, label, alt) with kind 'pic' (value = image path, cropped),
    'fit' (image path, whole) or 'box' (value = text on a BLUE tile)."""
    n = len(items)
    total = n * size + (n - 1) * gap
    x0 = (SLIDE_W - total) / 2 if x0 is None else x0
    xs = [x0 + i * (size + gap) for i in range(n)]
    for x, (kind, value, label, alt) in zip(xs, items):
        if kind == "pic":
            picture(slide, value, x, top, size, size, alt)
        elif kind == "fit":
            fitted_card(slide, value, x, top, size, size, alt)
        else:
            tile = block(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, top, size, size, BLUE, value, box_text, WHITE, f"Khoi {label}")
            round_corners(tile, size, size)
            shadow(tile)
        text(slide, x - 0.1, top + size + 0.12, size + 0.2, 0.4, [(label, label_size, True, DARK)], PP_ALIGN.CENTER)
    for i in range(n - 1):
        block(slide, MSO_SHAPE.RIGHT_ARROW, xs[i] + size + (gap - 0.22) / 2, top + size / 2 - 0.12, 0.22, 0.24, BLUE,
              name=f"Mui ten {i + 1}")
    return xs


def timeline(slide, rows, x=6.1, y=2.35, step=1.03, key_w=1.6, desc_w=4.7):
    """Vertical timeline: blue axis, dots, bold blue key, dark description. rows: list of (key, description)."""
    block(slide, MSO_SHAPE.RECTANGLE, x + 0.135, y + 0.2, 0.03, step * (len(rows) - 1), BLUE, name="Truc")
    for i, (key, desc) in enumerate(rows):
        yy = y + i * step
        block(slide, MSO_SHAPE.OVAL, x + 0.03, yy + 0.1, 0.24, 0.24, BLUE, name=f"Moc {key}")
        text(slide, x + 0.5, yy, key_w, 0.5, [(key, 22, True, BLUE)])
        text(slide, x + 0.5 + key_w, yy + 0.02, desc_w, 0.8, [(desc, 18, False, DARK)])


def number_card(slide, x, y, w, h, big, desc, fill=PALE, big_color=BLUE, desc_color=DARK, big_size=40):
    """Card with a big number and one short line under it."""
    card(slide, x, y, w, h, fill, f"The {big}")
    text(slide, x + 0.18, y, w - 0.36, h, [(big, big_size, True, big_color), (desc, 18, False, desc_color)],
         PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)


def table(slide, x, y, w, rows, col_w=None, size=16, row_h=0.42, header_fill=BLUE, band=PALE, center_cols=()):
    """Simple styled table: header row BLUE/white bold, banded rows. rows[0] is the header.
    Keep tables short (<= 7 rows): detail belongs in the script, not on the slide."""
    n_rows, n_cols = len(rows), len(rows[0])
    shape = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(w), Inches(row_h * n_rows))
    tbl = shape.table
    tbl.first_row = True
    col_w = col_w or [w / n_cols] * n_cols
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(row_h)
        for j, value in enumerate(row):
            cell = tbl.cell(i, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = header_fill if i == 0 else (band if i % 2 == 0 else WHITE)
            cell.margin_left = cell.margin_right = Inches(0.1)
            cell.margin_top = cell.margin_bottom = Inches(0.04)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            frame = cell.text_frame
            frame.word_wrap = True
            para = frame.paragraphs[0]
            para.alignment = PP_ALIGN.CENTER if (i == 0 or j in center_cols) else PP_ALIGN.LEFT
            run = para.add_run()
            run.text = str(value)
            run.font.name, run.font.size, run.font.bold = FONT, Pt(size), i == 0
            run.font.color.rgb = WHITE if i == 0 else DARK
    return shape


# ---------- entrance animations ----------
class Steps:
    """Group shapes into animation steps while drawing a slide.

        st = Steps(slide)
        picture(...); st.cut()            # step 1: shapes added since the last cut
        card(...); text(...); st.cut()    # step 2: card and its text appear together
        st.apply()                        # auto: each step fades in after the previous one
        st.apply(on_click=True)           # or: one click per step (presenter paces)

    Shapes drawn before the first cut that should stay visible (title) go in st.skip()."""

    def __init__(self, slide):
        self.slide, self.groups, self.mark = slide, [], len(slide.shapes)

    def skip(self):
        self.mark = len(self.slide.shapes)

    def cut(self):
        shapes = list(self.slide.shapes)[self.mark:]
        if shapes:
            self.groups.append(shapes)
        self.mark = len(self.slide.shapes)

    def cut_columns(self):
        """Split shapes added since the last cut into left-to-right steps (for chain(): tile + label,
        then arrow, then next tile...). Shapes that overlap horizontally share a step."""
        shapes = sorted(list(self.slide.shapes)[self.mark:], key=lambda s: s.left)
        group, right = [], None
        for shape in shapes:
            if group and shape.left >= right:
                self.groups.append(group)
                group, right = [], None
            group.append(shape)
            right = max(right or 0, shape.left + shape.width)
        if group:
            self.groups.append(group)
        self.mark = len(self.slide.shapes)

    def apply(self, on_click=False, step_ms=350, dur_ms=500, effect="fade"):
        animate(self.slide, self.groups, on_click, step_ms, dur_ms, effect)


_EFFECTS = {  # name -> (presetID, presetSubtype, animEffect filter or None for plain appear)
    "fade": (10, 0, "fade"),
    "wipe": (22, 8, "wipe(left)"),
    "appear": (1, 0, None),
}


def animate(slide, groups, on_click=False, step_ms=350, dur_ms=500, effect="fade"):
    """Entrance animation for groups of shapes (list of lists). Auto mode: the first group starts with the
    slide, each next group `step_ms` later. Click mode: one click per group. Replaces existing timing."""
    root = slide._element
    for old in root.findall(qn("p:timing")):
        root.remove(old)
    if not groups:
        return
    preset, subtype, filt = _EFFECTS[effect]
    ids = iter(range(3, 10000))
    E = lambda tag, **kw: etree.Element(qn(tag), **{k: str(v) for k, v in kw.items()})  # noqa: E731

    def sub(parent, tag, **kw):
        el = E(tag, **kw)
        parent.append(el)
        return el

    timing = E("p:timing")
    root_par = sub(sub(timing, "p:tnLst"), "p:par")
    root_ctn = sub(root_par, "p:cTn", id=1, dur="indefinite", restart="never", nodeType="tmRoot")
    seq = sub(sub(root_ctn, "p:childTnLst"), "p:seq", concurrent=1, nextAc="seek")
    main = sub(seq, "p:cTn", id=2, dur="indefinite", nodeType="mainSeq")
    main_list = sub(main, "p:childTnLst")

    def effect_node(parent, spid, node_type):
        par = sub(parent, "p:par")
        ctn = sub(par, "p:cTn", id=next(ids), presetID=preset, presetClass="entr", presetSubtype=subtype,
                  fill="hold", grpId=0, nodeType=node_type)
        sub(sub(ctn, "p:stCondLst"), "p:cond", delay=0)
        kids = sub(ctn, "p:childTnLst")
        st = sub(kids, "p:set")
        bh = sub(st, "p:cBhvr")
        c = sub(bh, "p:cTn", id=next(ids), dur=1, fill="hold")
        sub(sub(c, "p:stCondLst"), "p:cond", delay=0)
        sub(sub(bh, "p:tgtEl"), "p:spTgt", spid=spid)
        sub(sub(bh, "p:attrNameLst"), "p:attrName").text = "style.visibility"
        sub(sub(st, "p:to"), "p:strVal", val="visible")
        if filt:
            ae = sub(kids, "p:animEffect", transition="in", filter=filt)
            bh = sub(ae, "p:cBhvr")
            sub(bh, "p:cTn", id=next(ids), dur=dur_ms)
            sub(sub(bh, "p:tgtEl"), "p:spTgt", spid=spid)

    def click_par(delay_cond_auto):
        par = sub(main_list, "p:par")
        ctn = sub(par, "p:cTn", id=next(ids), fill="hold")
        conds = sub(ctn, "p:stCondLst")
        sub(conds, "p:cond", delay="indefinite")
        if delay_cond_auto:
            sub(sub(conds, "p:cond", evt="onBegin", delay=0), "p:tn", val=2)
        return sub(ctn, "p:childTnLst")

    if on_click:
        for group in groups:
            inner = click_par(False)
            par = sub(inner, "p:par")
            ctn = sub(par, "p:cTn", id=next(ids), fill="hold")
            sub(sub(ctn, "p:stCondLst"), "p:cond", delay=0)
            lst = sub(ctn, "p:childTnLst")
            for k, shape in enumerate(group):
                effect_node(lst, shape.shape_id, "clickEffect" if k == 0 else "withEffect")
    else:
        inner = click_par(True)
        for i, group in enumerate(groups):
            par = sub(inner, "p:par")
            ctn = sub(par, "p:cTn", id=next(ids), fill="hold")
            sub(sub(ctn, "p:stCondLst"), "p:cond", delay=i * step_ms)
            lst = sub(ctn, "p:childTnLst")
            for k, shape in enumerate(group):
                effect_node(lst, shape.shape_id, "afterEffect" if (k == 0 and i > 0) else "withEffect")
    prev = sub(seq, "p:prevCondLst")
    sub(sub(sub(prev, "p:cond", evt="onPrev", delay=0), "p:tgtEl"), "p:sldTgt")
    nxt = sub(seq, "p:nextCondLst")
    sub(sub(sub(nxt, "p:cond", evt="onNext", delay=0), "p:tgtEl"), "p:sldTgt")
    # bldP only for p:sp; an empty <p:bldLst/> makes PowerPoint reject the file as corrupt (seen 2026-12-07).
    sp_ids = [s.shape_id for g in groups for s in g if s._element.tag == qn("p:sp")]
    if sp_ids:
        bld = sub(timing, "p:bldLst")
        for spid in sp_ids:
            sub(bld, "p:bldP", spid=spid, grpId=0, animBg=1)
    # p:timing must follow p:transition (if any) and precede p:extLst
    ext = root.find(qn("p:extLst"))
    if ext is not None:
        ext.addprevious(timing)
    else:
        root.append(timing)


# ---------- transitions and notes ----------
def fade(slide):
    root = slide._element
    transition = etree.Element(f"{{{P}}}transition", spd="med")
    etree.SubElement(transition, f"{{{P}}}fade")
    anchor = root.find(qn("p:clrMapOvr"))
    if anchor is not None:
        anchor.addnext(transition)
    else:
        root.find(qn("p:cSld")).addnext(transition)


def set_notes(slide, body, images=(), credits=None):
    lines = [body]
    if images:
        lines += ["", "Nguồn ảnh:"]
        lines += [(credits or {}).get(Path(str(p)).name, f"{Path(str(p)).name}: ảnh của nhóm") for p in images]
    slide.notes_slide.notes_text_frame.text = "\n".join(lines)


def kichban_sections(md_text):
    """Split KICH_BAN_THUYET_TRINH.md into {slide_number: section_body} using '## Slide N:' headings."""
    parts = {}
    for m in re.finditer(r"^## Slide (\d+):.*?\n(.*?)(?=^## |\Z)", md_text, re.S | re.M):
        parts[int(m.group(1))] = m.group(2)
    return parts


def to_notes(body):
    """Markdown section -> plain notes text: drop ** and table rules, turn table rows into '- a; b; c'."""
    out = []
    for line in body.strip("\n").split("\n"):
        s = line.rstrip()
        if re.match(r"^\|[-| :]+\|$", s):
            continue
        if s.startswith("|"):
            s = "- " + "; ".join(c.strip() for c in s.strip("|").split("|"))
        out.append(s.replace("**", ""))
    return "\n".join(out)


def notes_from_script(prs, kichban_path, images_by_slide=None, credits=None, add_fade=True):
    """Speaker notes of slide N = section '## Slide N' of the detailed script, plus image credits."""
    sections = kichban_sections(Path(kichban_path).read_text(encoding="utf-8"))
    for n, slide in enumerate(prs.slides, start=1):
        if n in sections:
            set_notes(slide, to_notes(sections[n]), (images_by_slide or {}).get(n, ()), credits)
        if add_fade:
            fade(slide)


if __name__ == "__main__":
    import sys
    # contact sheet: python deck_kit.py sheet <png_dir> <out.png> [cols]
    if len(sys.argv) >= 4 and sys.argv[1] == "sheet":
        src, out = Path(sys.argv[2]), Path(sys.argv[3])
        cols = int(sys.argv[4]) if len(sys.argv) > 4 else 2
        files = sorted(src.glob("slide-*.png"), key=lambda p: int(re.findall(r"\d+", p.stem)[0]))
        ims = [Image.open(f).convert("RGB").resize((640, 360)) for f in files]
        rows = (len(ims) + cols - 1) // cols
        sheet = Image.new("RGB", (640 * cols, 360 * rows), "white")
        for k, im in enumerate(ims):
            sheet.paste(im, ((k % cols) * 640, (k // cols) * 360))
        sheet.save(out)
        print("sheet", out, len(ims), "slides")
    else:
        print(__doc__)
