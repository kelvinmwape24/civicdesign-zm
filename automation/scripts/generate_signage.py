# ============================================================
# CivicDesign ZM - Signage System Generator (v1.1)
# Author: Kelvin Mwape  |  0772 662 225  |  mwapekelvin18@gmail.com
# v1.1 fix:
#   - All text/marks positioned inside white SAFE AREA (bleed + 10 mm)
#   - English label auto-fits to safe-area width
#   - Category tag top-left, arrow top-right (both inside safe area)
#   - Designer credit strip pinned to bottom of safe area
#   - Subtle trim + safe-area print guides
# ============================================================

import os
from reportlab.lib.pagesizes import A3
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white, black

try:
    import cairosvg
except Exception:
    cairosvg = None

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_DIR = os.path.join(ROOT, "exports", "signage")
SVG_DIR = os.path.join(ROOT, "assets", "signage")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(SVG_DIR, exist_ok=True)

NAVY  = HexColor("#0B2545")
AMBER = HexColor("#F4A300")
GREEN = HexColor("#0E7C42")
RED   = HexColor("#C8302E")
SLATE = HexColor("#334155")
GREY  = HexColor("#94A3B8")

BLEED = 3 * mm
PAGE_W, PAGE_H = A3
INSET = BLEED + 10 * mm
SAFE_Y = INSET
SAFE_W = PAGE_W - 2 * INSET
SAFE_H = PAGE_H - 2 * INSET
CX = PAGE_W / 2
SAFE_TOP    = PAGE_H - INSET
SAFE_BOTTOM = INSET
SAFE_LEFT   = INSET
SAFE_RIGHT  = PAGE_W - INSET

SIGNS = [
    {"slug": "clinic_outpatients", "cat": "CLINIC",
     "en": "OUTPATIENTS", "bem": "ABALWALA ABALETUNGWA", "nya": "ODALA AKUBWERA",
     "accent": RED, "arrow": None},
    {"slug": "clinic_maternity", "cat": "CLINIC",
     "en": "MATERNITY", "bem": "ABACITI ABAKUBELEKA", "nya": "AMAYI AKUBADWA",
     "accent": RED, "arrow": None},
    {"slug": "clinic_pharmacy", "cat": "CLINIC",
     "en": "PHARMACY", "bem": "UMUTI", "nya": "MANKHWALA",
     "accent": RED, "arrow": None},
    {"slug": "school_block_a", "cat": "SCHOOL",
     "en": "BLOCK A - SCIENCES", "bem": "IBULOKO A - ISAYANSI", "nya": "BLOKU A - SAYANSI",
     "accent": NAVY, "arrow": None},
    {"slug": "school_block_b", "cat": "SCHOOL",
     "en": "BLOCK B - HUMANITIES", "bem": "IBULOKO B - ABANTU", "nya": "BLOKU B - ANTHU",
     "accent": NAVY, "arrow": None},
    {"slug": "school_library", "cat": "SCHOOL",
     "en": "LIBRARY", "bem": "ILAYIBULALI", "nya": "LAIBULALE",
     "accent": NAVY, "arrow": None},
    {"slug": "school_admin", "cat": "SCHOOL",
     "en": "ADMINISTRATION", "bem": "UBUKALAMBULI", "nya": "ADMINISITILASHONI",
     "accent": NAVY, "arrow": None},
    {"slug": "council_townhall", "cat": "COUNCIL",
     "en": "TOWN HALL", "bem": "IHALLI YA TAUNI", "nya": "HALLI YA TAUNI",
     "accent": GREEN, "arrow": "RIGHT"},
    {"slug": "council_market", "cat": "COUNCIL",
     "en": "MARKET", "bem": "ISOKO", "nya": "MSIKA",
     "accent": GREEN, "arrow": "LEFT"},
    {"slug": "council_clinic", "cat": "COUNCIL",
     "en": "CLINIC", "bem": "ICHIPATALA", "nya": "CHIPATALA",
     "accent": GREEN, "arrow": "UP"},
    {"slug": "council_police", "cat": "COUNCIL",
     "en": "POLICE", "bem": "AMAPOLISI", "nya": "APOLISI",
     "accent": GREEN, "arrow": "RIGHT"},
    {"slug": "room_101", "cat": "ROOM", "en": "101", "bem": "", "nya": "",
     "accent": SLATE, "arrow": None},
    {"slug": "room_102", "cat": "ROOM", "en": "102", "bem": "", "nya": "",
     "accent": SLATE, "arrow": None},
    {"slug": "room_lab1", "cat": "ROOM", "en": "LAB 1", "bem": "", "nya": "",
     "accent": SLATE, "arrow": None},
    {"slug": "room_lab2", "cat": "ROOM", "en": "LAB 2", "bem": "", "nya": "",
     "accent": SLATE, "arrow": None},
]


def draw_arrow(c, cx, cy, size, direction):
    c.saveState()
    c.translate(cx, cy)
    if direction == "RIGHT": c.rotate(0)
    elif direction == "LEFT": c.rotate(180)
    elif direction == "UP":   c.rotate(90)
    elif direction == "DOWN": c.rotate(-90)
    c.setFillColor(white)
    s = size
    p = c.beginPath()
    p.moveTo(-s, -s * 0.35)
    p.lineTo( 0.1 * s, -s * 0.35)
    p.lineTo( 0.1 * s, -s * 0.9)
    p.lineTo( s, 0)
    p.lineTo( 0.1 * s,  s * 0.9)
    p.lineTo( 0.1 * s,  s * 0.35)
    p.lineTo(-s,  s * 0.35)
    p.close()
    c.drawPath(p, stroke=0, fill=1)
    c.restoreState()


def fit_font_size(text, base_size, max_width_pt):
    if not text:
        return base_size
    est = len(text) * 0.58 * base_size
    if est <= max_width_pt:
        return base_size
    return base_size * (max_width_pt / est)


def draw_guides(c):
    c.setStrokeColor(GREY)
    c.setLineWidth(0.25)
    c.setDash(2, 2)
    c.rect(BLEED, BLEED, PAGE_W - 2 * BLEED, PAGE_H - 2 * BLEED, stroke=1, fill=0)
    c.rect(INSET, INSET, SAFE_W, SAFE_H, stroke=1, fill=0)
    c.setDash()


def draw_sign(c, sign):
    c.setFillColor(sign["accent"])
    c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)

    c.setFillColor(white)
    c.rect(INSET, INSET, SAFE_W, SAFE_H, stroke=0, fill=1)

    c.setFillColor(sign["accent"])
    c.setFont("Helvetica-Bold", 16)
    c.drawString(SAFE_LEFT + 8 * mm, SAFE_TOP - 10 * mm, sign["cat"])

    if sign["arrow"]:
        cx = SAFE_RIGHT - 18 * mm
        cy = SAFE_TOP - 14 * mm
        c.setFillColor(sign["accent"])
        c.circle(cx, cy, 11 * mm, stroke=0, fill=1)
        draw_arrow(c, cx, cy, 7 * mm, sign["arrow"])

    if sign["cat"] == "ROOM":
        c.setFillColor(sign["accent"])
        c.setFont("Helvetica-Bold", 260)
        c.drawCentredString(CX, SAFE_Y + SAFE_H * 0.36, sign["en"])
    else:
        max_w = SAFE_W - 50 * mm
        base = 110
        size = fit_font_size(sign["en"], base, max_w)
        y_en    = SAFE_Y + SAFE_H * 0.62
        y_div   = SAFE_Y + SAFE_H * 0.54
        y_bem   = SAFE_Y + SAFE_H * 0.44
        y_nya   = SAFE_Y + SAFE_H * 0.34

        c.setFillColor(sign["accent"])
        c.setFont("Helvetica-Bold", size)
        c.drawCentredString(CX, y_en, sign["en"])

        c.setStrokeColor(sign["accent"])
        c.setLineWidth(2)
        c.line(SAFE_LEFT + 25 * mm, y_div, SAFE_RIGHT - 25 * mm, y_div)

        c.setFillColor(black)
        c.setFont("Helvetica", 40)
        c.drawCentredString(CX, y_bem, sign["bem"])
        c.drawCentredString(CX, y_nya, sign["nya"])

    strip_h = 10 * mm
    c.setFillColor(sign["accent"])
    c.rect(SAFE_LEFT, SAFE_BOTTOM, SAFE_W, strip_h, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(SAFE_LEFT + 6 * mm, SAFE_BOTTOM + 3.2 * mm,
                 "Designed by Kelvin Mwape  |  0772 662 225  |  mwapekelvin18@gmail.com  |  Kabwe, Zambia")

    draw_guides(c)


def make_svg(sign):
    accent_hex = "#%02X%02X%02X" % (
        int(sign["accent"].red * 255),
        int(sign["accent"].green * 255),
        int(sign["accent"].blue * 255),
    )
    inset = 13
    safe_w = 420 - 2 * inset
    cx = 210
    safe_y = inset
    safe_h = 297 - 2 * inset

    if sign["cat"] == "ROOM":
        body = f'<text x="{cx}" y="{297 - (safe_y + safe_h * 0.36)}" text-anchor="middle" font-family="Helvetica,Arial" font-weight="700" font-size="110" fill="{accent_hex}">{sign["en"]}</text>'
    else:
        max_w = safe_w - 50
        est = max(1, len(sign["en"])) * 0.58 * 40
        fs = 40 if est <= max_w else 40 * (max_w / est)
        y_en  = 297 - (safe_y + safe_h * 0.62)
        y_div = 297 - (safe_y + safe_h * 0.54)
        y_bem = 297 - (safe_y + safe_h * 0.44)
        y_nya = 297 - (safe_y + safe_h * 0.34)
        body = f'''
  <text x="{cx}" y="{y_en}" text-anchor="middle" font-family="Helvetica,Arial" font-weight="700" font-size="{fs:.1f}" fill="{accent_hex}">{sign["en"]}</text>
  <line x1="{inset+25}" y1="{y_div}" x2="{420-inset-25}" y2="{y_div}" stroke="{accent_hex}" stroke-width="1"/>
  <text x="{cx}" y="{y_bem}" text-anchor="middle" font-family="Helvetica,Arial" font-size="14" fill="#0B0B0B">{sign["bem"]}</text>
  <text x="{cx}" y="{y_nya}" text-anchor="middle" font-family="Helvetica,Arial" font-size="14" fill="#0B0B0B">{sign["nya"]}</text>
        '''

    strip_y = 297 - inset - 10
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297">
  <rect x="0" y="0" width="420" height="297" fill="{accent_hex}"/>
  <rect x="{inset}" y="{inset}" width="{safe_w}" height="{safe_h}" fill="#FFFFFF"/>
  <text x="{inset+8}" y="{inset+10}" font-family="Helvetica,Arial" font-weight="700" font-size="8" fill="{accent_hex}">{sign["cat"]}</text>
  {body}
  <rect x="{inset}" y="{strip_y}" width="{safe_w}" height="10" fill="{accent_hex}"/>
  <text x="{inset+6}" y="{strip_y+6.3}" font-family="Helvetica,Arial" font-weight="700" font-size="4.4" fill="#FFFFFF">Designed by Kelvin Mwape  |  0772 662 225  |  mwapekelvin18@gmail.com  |  Kabwe, Zambia</text>
</svg>
'''
    out = os.path.join(SVG_DIR, f'{sign["slug"]}.svg')
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)
    return out


def main():
    pdf_path = os.path.join(OUT_DIR, "civic_signage_A3.pdf")
    c = canvas.Canvas(pdf_path, pagesize=(PAGE_W, PAGE_H))
    c.setTitle("CivicDesign ZM - Signage System v1.1")
    c.setAuthor("Kelvin Mwape")
    c.setSubject("Print-ready signage: clinic, school, council, room numbers")

    for sign in SIGNS:
        draw_sign(c, sign)
        c.showPage()
        make_svg(sign)
    c.save()
    print(f"Wrote {pdf_path} ({len(SIGNS)} pages)")
    print(f"Wrote {len(SIGNS)} SVG sources -> assets/signage/")

    if cairosvg:
        ok = 0
        for sign in SIGNS:
            try:
                src = os.path.join(SVG_DIR, f'{sign["slug"]}.svg')
                dst = os.path.join(OUT_DIR, f'{sign["slug"]}.png')
                cairosvg.svg2png(url=src, write_to=dst, output_width=1600)
                ok += 1
            except Exception as e:
                print("PNG preview skipped:", sign["slug"], e)
        print(f"PNG previews: {ok}/{len(SIGNS)}")


if __name__ == "__main__":
    main()
