# ============================================================
# CivicDesign ZM - Signage System Generator (v1)
# Author: Kelvin Mwape  |  0772 662 225  |  mwapekelvin18@gmail.com
# Output:
#   exports/signage/civic_signage_A3.pdf     (A3 + 3mm bleed, multi-page)
#   assets/signage/<slug>.svg                (editable vector source)
#   exports/signage/<slug>.png               (1080px preview)
# Categories: clinic / school / council / room numbers
# Languages: English + Bemba + Nyanja
# ============================================================

import os
from reportlab.lib.pagesizes import A3
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.utils import ImageReader

try:
    import cairosvg  # optional for PNG preview
except Exception:
    cairosvg = None

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_DIR = os.path.join(ROOT, "exports", "signage")
SVG_DIR = os.path.join(ROOT, "assets", "signage")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(SVG_DIR, exist_ok=True)

# Palette (print-safe)
NAVY   = HexColor("#0B2545")
AMBER  = HexColor("#F4A300")
WHITE  = white
BLACK  = black
GREEN  = HexColor("#0E7C42")  # "go / direction" accent
RED    = HexColor("#C8302E")  # clinic / caution accent
SLATE  = HexColor("#334155")

# Page geometry — A3 landscape + 3 mm bleed each side
BLEED = 3 * mm
PAGE_W, PAGE_H = A3  # 420 x 297 mm
TRIM_W = PAGE_W - 2 * BLEED
TRIM_H = PAGE_H - 2 * BLEED

# ---------- Sign definitions ----------
# Each sign: slug, category, English, Bemba, Nyanja, icon (for direction arrow optional)
SIGNS = [
    # Clinic
    {"slug": "clinic_outpatients", "cat": "CLINIC",
     "en": "OUTPATIENTS", "bem": "ABALWALA ABALETUNGWA", "nya": "ODALA AKUBWERA",
     "accent": RED, "arrow": None},
    {"slug": "clinic_maternity", "cat": "CLINIC",
     "en": "MATERNITY", "bem": "ABACITI ABAKUBELEKA", "nya": "AMAYI AKUBADWA",
     "accent": RED, "arrow": None},
    {"slug": "clinic_pharmacy", "cat": "CLINIC",
     "en": "PHARMACY", "bem": "UMUTI", "nya": "MANKHWALA",
     "accent": RED, "arrow": None},
    # School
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
    # Council directions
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
    # Room numbers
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
    """Draw a chunky arrow centered at (cx, cy)."""
    c.saveState()
    c.translate(cx, cy)
    if direction == "RIGHT":
        c.rotate(0)
    elif direction == "LEFT":
        c.rotate(180)
    elif direction == "UP":
        c.rotate(90)
    elif direction == "DOWN":
        c.rotate(-90)
    c.setFillColor(WHITE)
    s = size
    p = c.beginPath()
    p.moveTo(-s, -s * 0.35)
    p.lineTo( 0.1 * s, -s * 0.35)
    p.lineTo( 0.1 * s, -s * 0.9)
    p.lineTo( s, 0)
    p.lineTo( 0.1 * s, s * 0.9)
    p.lineTo( 0.1 * s, s * 0.35)
    p.lineTo(-s, s * 0.35)
    p.close()
    c.drawPath(p, stroke=0, fill=1)
    c.restoreState()


def draw_sign(c, sign):
    """Draw one A3 sign (with bleed) onto the current page."""
    # Bleed background = accent color
    c.setFillColor(sign["accent"])
    c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)

    # Inner white panel (inset from trim by 10 mm — safe area)
    inset = BLEED + 10 * mm
    c.setFillColor(WHITE)
    c.rect(inset, inset, PAGE_W - 2 * inset, PAGE_H - 2 * inset, stroke=0, fill=1)

    # Category tag top-left
    c.setFillColor(sign["accent"])
    c.setFont("Helvetica-Bold", 18)
    c.drawString(inset + 8 * mm, PAGE_H - inset - 14 * mm, sign["cat"])

    # Arrow (optional) top-right
    if sign["arrow"]:
        cx = PAGE_W - inset - 26 * mm
        cy = PAGE_H - inset - 22 * mm
        c.setFillColor(sign["accent"])
        c.circle(cx, cy, 14 * mm, stroke=0, fill=1)
        draw_arrow(c, cx, cy, 9 * mm, sign["arrow"])

    # English main label — massive, bold
    if sign["cat"] == "ROOM":
        # Room number — huge centered numeral
        c.setFillColor(sign["accent"])
        c.setFont("Helvetica-Bold", 220)
        c.drawCentredString(PAGE_W / 2, PAGE_H * 0.42, sign["en"])
    else:
        # Big English heading
        c.setFillColor(sign["accent"])
        c.setFont("Helvetica-Bold", 96)
        c.drawCentredString(PAGE_W / 2, PAGE_H * 0.58, sign["en"])
        # Divider
        c.setStrokeColor(sign["accent"])
        c.setLineWidth(2)
        c.line(inset + 25 * mm, PAGE_H * 0.52, PAGE_W - inset - 25 * mm, PAGE_H * 0.52)
        # Bemba
        c.setFillColor(BLACK)
        c.setFont("Helvetica", 44)
        c.drawCentredString(PAGE_W / 2, PAGE_H * 0.44, sign["bem"])
        # Nyanja
        c.setFont("Helvetica", 44)
        c.drawCentredString(PAGE_W / 2, PAGE_H * 0.36, sign["nya"])

    # Bottom credit strip (designer mark — small, tasteful)
    c.setFillColor(sign["accent"])
    c.rect(inset, inset, PAGE_W - 2 * inset, 10 * mm, stroke=0, fill=1)
    c.setFillColor(WHITE)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(inset + 6 * mm, inset + 3.2 * mm,
                 "Designed by Kelvin Mwape  |  0772 662 225  |  mwapekelvin18@gmail.com  |  Kabwe, Zambia")


def make_svg(sign):
    """Emit a print-ready SVG source (mm units, 420x297, bleed via viewBox)."""
    accent_hex = "#%02X%02X%02X" % (
        int(sign["accent"].red * 255),
        int(sign["accent"].green * 255),
        int(sign["accent"].blue * 255),
    )
    cat = sign["cat"]
    if cat == "ROOM":
        body = f'''
        <text x="210" y="170" text-anchor="middle" font-family="Helvetica,Arial" font-weight="700" font-size="200" fill="{accent_hex}">{sign["en"]}</text>
        '''
    else:
        body = f'''
        <text x="210" y="170" text-anchor="middle" font-family="Helvetica,Arial" font-weight="700" font-size="42" fill="{accent_hex}">{sign["en"]}</text>
        <line x1="40" y1="150" x2="380" y2="150" stroke="{accent_hex}" stroke-width="1"/>
        <text x="210" y="128" text-anchor="middle" font-family="Helvetica,Arial" font-size="20" fill="#0B0B0B">{sign["bem"]}</text>
        <text x="210" y="104" text-anchor="middle" font-family="Helvetica,Arial" font-size="20" fill="#0B0B0B">{sign["nya"]}</text>
        '''
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297">
  <rect x="0" y="0" width="420" height="297" fill="{accent_hex}"/>
  <rect x="13" y="13" width="394" height="271" fill="#FFFFFF"/>
  <text x="22" y="30" font-family="Helvetica,Arial" font-weight="700" font-size="9" fill="{accent_hex}">{cat}</text>
  {body}
  <rect x="13" y="274" width="394" height="10" fill="{accent_hex}"/>
  <text x="22" y="280.5" font-family="Helvetica,Arial" font-weight="700" font-size="5" fill="#FFFFFF">Designed by Kelvin Mwape  |  0772 662 225  |  mwapekelvin18@gmail.com  |  Kabwe, Zambia</text>
</svg>
'''
    out = os.path.join(SVG_DIR, f'{sign["slug"]}.svg')
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)
    return out


def main():
    pdf_path = os.path.join(OUT_DIR, "civic_signage_A3.pdf")
    c = canvas.Canvas(pdf_path, pagesize=(PAGE_W, PAGE_H))
    c.setTitle("CivicDesign ZM - Signage System")
    c.setAuthor("Kelvin Mwape")
    c.setSubject("Print-ready signage: clinic, school, council, room numbers")

    for sign in SIGNS:
        draw_sign(c, sign)
        c.showPage()
        make_svg(sign)
    c.save()
    print(f"Wrote {pdf_path} ({len(SIGNS)} pages)")
    print(f"Wrote {len(SIGNS)} SVG sources -> assets/signage/")

    # Optional PNG previews (CairoSVG may fail on Windows DLL — safe fallback)
    if cairosvg:
        for sign in SIGNS:
            try:
                src = os.path.join(SVG_DIR, f'{sign["slug"]}.svg')
                dst = os.path.join(OUT_DIR, f'{sign["slug"]}.png')
                cairosvg.svg2png(url=src, write_to=dst, output_width=1600)
            except Exception as e:
                print("PNG preview skipped for", sign["slug"], "->", e)


if __name__ == "__main__":
    main()
