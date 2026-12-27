# ============================================================
# CivicDesign ZM - Public Notice Posters (v1.1)
# Author: Kelvin Mwape  |  0772 662 225  |  mwapekelvin18@gmail.com
# v1.1 fix:
#   - Compact vertical rhythm so all content fits inside safe area
#   - Auto-fit headline (max 2 lines, shrinks if needed)
#   - Category pill inset 4mm from safe area top-left
#   - Bullet / schedule / tiers / terms rows use tighter row heights
#   - Draw-time overflow guard prints a warning if content spills
# Output:
#   exports/notices/civic_notices_A3.pdf
#   exports/notices/civic_notices_A2.pdf
#   assets/notices/<slug>.svg
# ============================================================

import os
from reportlab.lib.pagesizes import A3, A2
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white

try:
    import cairosvg
except Exception:
    cairosvg = None

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_DIR = os.path.join(ROOT, "exports", "notices")
SVG_DIR = os.path.join(ROOT, "assets", "notices")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(SVG_DIR, exist_ok=True)

NAVY  = HexColor("#0B2545")
AMBER = HexColor("#F4A300")
GREEN = HexColor("#0E7C42")
RED   = HexColor("#C8302E")
BLUE  = HexColor("#1D4ED8")
SLATE = HexColor("#334155")
LIGHT = HexColor("#F2F4F7")
GREY  = HexColor("#94A3B8")
INK   = HexColor("#0B0B0B")

BLEED = 3 * mm
CREDIT = "Designed by Kelvin Mwape  |  0772 662 225  |  mwapekelvin18@gmail.com  |  Kabwe, Zambia"


POSTERS = [
    {
        "slug": "health_campaign",
        "cat": "HEALTH",
        "accent": RED,
        "headline_en": "KEEP YOUR COMMUNITY HEALTHY",
        "headline_bem": "ISANI UBUMI BWA BANTU",
        "headline_nya": "SUNGANI THANZI LA ANTHU",
        "subtitle": "Simple steps that save lives every day",
        "bullets": [
            ("Wash hands with soap",          "Sambani amaboko ne sopo",       "Sambani manja ndi sopo"),
            ("Boil drinking water",           "Fubani amenshi ya kunwa",       "Wiritsani madzi akumwa"),
            ("Cover all food",                "Fikeni ifyakulya fyonse",       "Phimbani chakudya chonse"),
            ("Get tested for TB and HIV",     "Yesebesheni TB na HIV",         "Yeserani TB ndi HIV"),
            ("Go to clinic if fever lasts 2 days", "Yeni ku chipatala nga umurimbo wafika 2 days", "Pitani ku chipatala ngati kutentha kwa masiku awiri"),
        ],
        "footer_note": "Free testing at Kabwe Central Clinic  |  Mon–Fri 08:00–16:00",
    },
    {
        "slug": "waste_schedule",
        "cat": "COUNCIL",
        "accent": GREEN,
        "headline_en": "WASTE COLLECTION SCHEDULE",
        "headline_bem": "UKULENGA IFYABULA",
        "headline_nya": "NDONDOMEKO YOTOLERA ZINYALANYA",
        "subtitle": "Put your bin out the night before",
        "schedule": [
            ("MON", "Zone A — Town Centre"),
            ("TUE", "Zone B — Kabwe East"),
            ("WED", "Zone C — Kawama"),
            ("THU", "Zone D — Chowa"),
            ("FRI", "Zone E — Makululu"),
            ("SAT", "Bulky waste (by appointment)"),
        ],
        "footer_note": "Report missed collections: Kabwe Municipal Council  |  0977 000 000",
    },
    {
        "slug": "tax_deadline",
        "cat": "TAX",
        "accent": BLUE,
        "headline_en": "PAY YOUR LOCAL TAX BEFORE 31 MARCH",
        "headline_bem": "FUTANI ISHISHI YA BOMA PA 31 MARCH",
        "headline_nya": "LIPIRANI MSONKHO WA BOMA PA 31 MARCH",
        "subtitle": "Avoid penalties — pay on time",
        "tiers": [
            ("Market stall",     "K150 / year"),
            ("Small shop",       "K600 / year"),
            ("Garage / workshop", "K1,200 / year"),
        ],
        "warning": "Late payment adds a 10% penalty after 31 March.",
        "footer_note": "Pay at Kabwe Civic Centre  |  Mon–Fri 08:00–16:30",
    },
    {
        "slug": "school_term",
        "cat": "SCHOOL",
        "accent": NAVY,
        "headline_en": "SCHOOL TERM CALENDAR 2026",
        "headline_bem": "IKALENDA YA CITENGO 2026",
        "headline_nya": "KALENDA YA SUKULU 2026",
        "subtitle": "Plan ahead — mark your dates",
        "terms": [
            ("TERM 1", "13 Jan – 10 Apr", "Fees due: 10 Jan"),
            ("TERM 2", " 5 May – 7 Aug",  "Fees due: 28 Apr"),
            ("TERM 3", " 8 Sep – 4 Dec",  "Fees due: 1 Sep"),
        ],
        "footer_note": "Registration at Kashiba Secondary School  |  08:00–15:00",
    },
]


def draw_guides(c, page_w, page_h, inset):
    c.setStrokeColor(GREY)
    c.setLineWidth(0.25)
    c.setDash(2, 2)
    c.rect(BLEED, BLEED, page_w - 2 * BLEED, page_h - 2 * BLEED, stroke=1, fill=0)
    c.rect(inset, inset, page_w - 2 * inset, page_h - 2 * inset, stroke=1, fill=0)
    c.setDash()


def fit_size(text, base, max_w):
    if not text:
        return base
    est = len(text) * 0.58 * base
    return base if est <= max_w else base * (max_w / est)


def wrap_2(text, max_chars):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) <= max_chars:
            cur = (cur + " " + w).strip()
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > 2:
        lines = [lines[0], " ".join(lines[1:])]
    return lines


def draw_bullets(c, x, y_bottom_guard, y, items, accent):
    row_h = 24 * mm
    for i, (en, bem, nya) in enumerate(items, 1):
        if y - row_h < y_bottom_guard:
            print(f"WARNING: bullets overflow at bullet {i} — skipped")
            break
        r = 6 * mm
        c.setFillColor(accent)
        c.circle(x + r, y - r - 1 * mm, r, stroke=0, fill=1)
        c.setFillColor(white)
        c.setFont("Helvetica-Bold", 18)
        c.drawCentredString(x + r, y - r - 3.5 * mm, str(i))
        c.setFillColor(INK)
        c.setFont("Helvetica-Bold", 22)
        c.drawString(x + 18 * mm, y - 5 * mm, en)
        c.setFillColor(SLATE)
        c.setFont("Helvetica", 13)
        c.drawString(x + 18 * mm, y - 11.5 * mm, f"Bemba: {bem}")
        c.drawString(x + 18 * mm, y - 16.5 * mm, f"Nyanja: {nya}")
        y -= row_h
    return y


def draw_schedule(c, x, y_bottom_guard, y, rows, col_w, accent):
    row_h = 18 * mm
    for day, desc in rows:
        if y - row_h < y_bottom_guard:
            print("WARNING: schedule overflow")
            break
        c.setFillColor(accent)
        c.roundRect(x, y - row_h + 2 * mm, 24 * mm, row_h - 3 * mm, 3 * mm, stroke=0, fill=1)
        c.setFillColor(white)
        c.setFont("Helvetica-Bold", 18)
        c.drawCentredString(x + 12 * mm, y - row_h / 2 - 0.5 * mm, day)
        c.setFillColor(INK)
        c.setFont("Helvetica-Bold", 20)
        c.drawString(x + 30 * mm, y - row_h / 2 - 0.5 * mm, desc)
        c.setStrokeColor(GREY)
        c.setLineWidth(0.3)
        c.line(x, y - row_h, x + col_w, y - row_h)
        y -= row_h + 2 * mm
    return y


def draw_tiers(c, x, y_bottom_guard, y, tiers, col_w, accent):
    row_h = 18 * mm
    for label, amount in tiers:
        if y - row_h < y_bottom_guard:
            print("WARNING: tiers overflow")
            break
        c.setFillColor(LIGHT)
        c.roundRect(x, y - row_h + 2 * mm, col_w, row_h - 3 * mm, 2 * mm, stroke=0, fill=1)
        c.setFillColor(INK)
        c.setFont("Helvetica-Bold", 20)
        c.drawString(x + 5 * mm, y - row_h / 2 - 0.5 * mm, label)
        c.setFillColor(accent)
        c.setFont("Helvetica-Bold", 22)
        c.drawRightString(x + col_w - 5 * mm, y - row_h / 2 - 0.5 * mm, amount)
        y -= row_h + 3 * mm
    return y


def draw_terms(c, x, y_bottom_guard, y, terms, col_w, accent):
    row_h = 20 * mm
    for label, dates, fees in terms:
        if y - row_h < y_bottom_guard:
            print("WARNING: terms overflow")
            break
        c.setFillColor(accent)
        c.roundRect(x, y - row_h + 2 * mm, col_w, row_h - 3 * mm, 2 * mm, stroke=0, fill=1)
        c.setFillColor(white)
        c.setFont("Helvetica-Bold", 18)
        c.drawString(x + 5 * mm, y - row_h / 2 + 2 * mm, label)
        c.setFont("Helvetica-Bold", 16)
        c.drawString(x + 5 * mm, y - row_h / 2 - 4 * mm, dates)
        c.setFont("Helvetica", 12)
        c.drawRightString(x + col_w - 5 * mm, y - row_h / 2 - 4 * mm, fees)
        y -= row_h + 3 * mm
    return y


def draw_poster(c, poster, page_w, page_h):
    inset = BLEED + 10 * mm
    accent = poster["accent"]
    safe_left = inset
    safe_right = page_w - inset
    safe_top = page_h - inset
    safe_bottom = inset
    cx = page_w / 2

    # bleed + safe
    c.setFillColor(accent)
    c.rect(0, 0, page_w, page_h, stroke=0, fill=1)
    c.setFillColor(white)
    c.rect(inset, inset, page_w - 2 * inset, page_h - 2 * inset, stroke=0, fill=1)

    # category pill — inset 4 mm from safe-area top-left
    pill_w = 62 * mm
    pill_h = 12 * mm
    pill_x = safe_left + 4 * mm
    pill_y = safe_top - pill_h - 4 * mm
    c.setFillColor(accent)
    c.roundRect(pill_x, pill_y, pill_w, pill_h, 2 * mm, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(pill_x + pill_w / 2, pill_y + 4 * mm, poster["cat"])

    # headline — auto-fit, max 2 lines
    head_w = safe_right - safe_left - 30 * mm
    head_base = 64 if page_w > 450 * mm else 48
    lines = wrap_2(poster["headline_en"], 22)
    head_size = head_base
    for ln in lines:
        head_size = min(head_size, fit_size(ln, head_base, head_w))
    y = pill_y - 14 * mm
    c.setFillColor(accent)
    c.setFont("Helvetica-Bold", head_size)
    for ln in lines:
        c.drawCentredString(cx, y, ln)
        y -= head_size * 1.05

    # Bemba + Nyanja subheads
    c.setFillColor(SLATE)
    c.setFont("Helvetica-Oblique", 14)
    c.drawCentredString(cx, y - 2 * mm, poster["headline_bem"])
    c.drawCentredString(cx, y - 9 * mm, poster["headline_nya"])

    # divider
    y -= 16 * mm
    c.setStrokeColor(accent)
    c.setLineWidth(2.5)
    c.line(safe_left + 18 * mm, y, safe_right - 18 * mm, y)

    # subtitle
    y -= 10 * mm
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(cx, y, poster["subtitle"])

    # body
    y -= 8 * mm
    body_x = safe_left + 12 * mm
    body_w = page_w - 2 * (safe_left + 12 * mm)
    bottom_guard = safe_bottom + 32 * mm  # leave room for footer note + credit strip

    if "bullets" in poster:
        draw_bullets(c, body_x, bottom_guard, y, poster["bullets"], accent)
    elif "schedule" in poster:
        draw_schedule(c, body_x, bottom_guard, y, poster["schedule"], body_w, accent)
    elif "tiers" in poster:
        y2 = draw_tiers(c, body_x, bottom_guard, y, poster["tiers"], body_w, accent)
        if y2 - 14 * mm >= bottom_guard:
            c.setFillColor(RED)
            c.roundRect(body_x, y2 - 14 * mm, body_w, 12 * mm, 2 * mm, stroke=0, fill=1)
            c.setFillColor(white)
            c.setFont("Helvetica-Bold", 16)
            c.drawCentredString(body_x + body_w / 2, y2 - 10 * mm, poster["warning"])
        else:
            print("WARNING: tax warning overflow")
    elif "terms" in poster:
        draw_terms(c, body_x, bottom_guard, y, poster["terms"], body_w, accent)

    # footer note + credit strip
    c.setFillColor(SLATE)
    c.setFont("Helvetica-Oblique", 12)
    c.drawCentredString(cx, safe_bottom + 18 * mm, poster["footer_note"])

    strip_h = 10 * mm
    c.setFillColor(accent)
    c.rect(safe_left, safe_bottom, safe_right - safe_left, strip_h, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(safe_left + 5 * mm, safe_bottom + 3.4 * mm, CREDIT)

    draw_guides(c, page_w, page_h, inset)


def make_svg(poster):
    accent_hex = "#%02X%02X%02X" % (
        int(poster["accent"].red * 255),
        int(poster["accent"].green * 255),
        int(poster["accent"].blue * 255),
    )
    W, H = 297, 420
    inset = 13
    head_esc = (poster["headline_en"] or "").replace("&", "&amp;").replace("<", "&lt;")
    body_lines = []
    y = 90
    if "bullets" in poster:
        for i, (en, bem, nya) in enumerate(poster["bullets"], 1):
            body_lines.append(f'<text x="32" y="{y}" font-family="Helvetica,Arial" font-weight="700" font-size="7.5" fill="#0B0B0B">{i}. {en}</text>')
            body_lines.append(f'<text x="32" y="{y+6.5}" font-family="Helvetica,Arial" font-size="4.5" fill="#334155">Bemba: {bem}</text>')
            body_lines.append(f'<text x="32" y="{y+12}" font-family="Helvetica,Arial" font-size="4.5" fill="#334155">Nyanja: {nya}</text>')
            y += 26
    elif "schedule" in poster:
        for day, desc in poster["schedule"]:
            body_lines.append(f'<text x="32" y="{y+6}" font-family="Helvetica,Arial" font-weight="700" font-size="6.5" fill="#0B0B0B">{day} — {desc}</text>')
            y += 14
    elif "tiers" in poster:
        for label, amount in poster["tiers"]:
            body_lines.append(f'<text x="32" y="{y+6}" font-family="Helvetica,Arial" font-weight="700" font-size="6.5" fill="#0B0B0B">{label}</text>')
            body_lines.append(f'<text x="260" y="{y+6}" text-anchor="end" font-family="Helvetica,Arial" font-weight="700" font-size="6.5" fill="{accent_hex}">{amount}</text>')
            y += 14
    elif "terms" in poster:
        for label, dates, fees in poster["terms"]:
            body_lines.append(f'<text x="32" y="{y+6}" font-family="Helvetica,Arial" font-weight="700" font-size="6.5" fill="#0B0B0B">{label}: {dates} ({fees})</text>')
            y += 14

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="420mm" viewBox="0 0 {W} {H}">
  <rect x="0" y="0" width="{W}" height="{H}" fill="{accent_hex}"/>
  <rect x="{inset}" y="{inset}" width="{W-2*inset}" height="{H-2*inset}" fill="#FFFFFF"/>
  <rect x="{inset+4}" y="{inset+4}" width="62" height="12" rx="2" fill="{accent_hex}"/>
  <text x="{inset+35}" y="{inset+11.5}" text-anchor="middle" font-family="Helvetica,Arial" font-weight="700" font-size="6.5" fill="#FFFFFF">{poster["cat"]}</text>
  <text x="{W/2}" y="60" text-anchor="middle" font-family="Helvetica,Arial" font-weight="700" font-size="12" fill="{accent_hex}">{head_esc}</text>
  <text x="{W/2}" y="70" text-anchor="middle" font-family="Helvetica,Arial" font-style="italic" font-size="4.5" fill="#334155">{poster["headline_bem"]}</text>
  <line x1="30" y1="76" x2="{W-30}" y2="76" stroke="{accent_hex}" stroke-width="1"/>
  {"".join(body_lines)}
  <rect x="{inset}" y="{H-inset-10}" width="{W-2*inset}" height="10" fill="{accent_hex}"/>
  <text x="{inset+5}" y="{H-inset-4}" font-family="Helvetica,Arial" font-weight="700" font-size="3.4" fill="#FFFFFF">Designed by Kelvin Mwape  |  0772 662 225  |  mwapekelvin18@gmail.com  |  Kabwe, Zambia</text>
</svg>
'''
    out = os.path.join(SVG_DIR, f'{poster["slug"]}.svg')
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)
    return out


def build(pdf_name, page_size):
    pdf_path = os.path.join(OUT_DIR, pdf_name)
    c = canvas.Canvas(pdf_path, pagesize=page_size)
    c.setTitle(f"CivicDesign ZM - Public Notices ({pdf_name})")
    c.setAuthor("Kelvin Mwape")
    c.setSubject("Print-ready public notice posters: health, waste, tax, school")
    page_w, page_h = page_size
    for p in POSTERS:
        draw_poster(c, p, page_w, page_h)
        c.showPage()
    c.save()
    print("Wrote", pdf_path)


def main():
    build("civic_notices_A3.pdf", A3)
    build("civic_notices_A2.pdf", A2)
    for p in POSTERS:
        make_svg(p)
    print(f"Wrote {len(POSTERS)} SVG sources -> assets/notices/")

    if cairosvg:
        ok = 0
        for p in POSTERS:
            try:
                src = os.path.join(SVG_DIR, f'{p["slug"]}.svg')
                dst = os.path.join(OUT_DIR, f'{p["slug"]}.png')
                cairosvg.svg2png(url=src, write_to=dst, output_width=1600)
                ok += 1
            except Exception as e:
                print("PNG preview skipped:", p["slug"], e)
        print(f"PNG previews: {ok}/{len(POSTERS)}")


if __name__ == "__main__":
    main()
