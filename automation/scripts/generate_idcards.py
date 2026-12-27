# ============================================================
# CivicDesign ZM - Student ID Card Generator (v2)
# Author: Kelvin Mwape  |  0772 662 225  |  mwapekelvin18@gmail.com
# A4 sheets, CR80 (85.6 x 54 mm) cards, front + back, QR code,
# real student photos with safe fallback, designer credit strip.
# Run from repo root:  python automation/scripts/generate_idcards.py
# ============================================================

import os
import csv

import qrcode
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.utils import ImageReader
from PIL import Image, ImageOps

# ---------- Paths ----------
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CSV_PATH = os.path.join(ROOT, "automation", "data", "students.csv")
OUT_DIR = os.path.join(ROOT, "exports", "idcards")
OUT_PDF = os.path.join(OUT_DIR, "student_id_cards.pdf")
FALLBACK_PHOTO = os.path.join(ROOT, "assets", "photos", "kelvin_portrait.jpg")
os.makedirs(OUT_DIR, exist_ok=True)

# ---------- Brand ----------
NAVY = HexColor("#0B2545")
AMBER = HexColor("#F4A300")
LIGHT = HexColor("#F2F4F7")
GREY = HexColor("#5A6472")

# ---------- Card geometry (CR80) ----------
CARD_W = 85.6 * mm
CARD_H = 54.0 * mm
COLS = 2
ROWS = 4
MARGIN = 10 * mm

# ---------- Designer credit ----------
CREDIT = "Designed by Kelvin Mwape  |  0772 662 225  |  mwapekelvin18@gmail.com  |  Kabwe, Zambia"

# ---------- Helpers ----------
def resolve_photo(path):
    """Return PIL Image or None. Tries row path, then fallback."""
    for p in (path, FALLBACK_PHOTO):
        if not p:
            continue
        full = p if os.path.isabs(p) else os.path.join(ROOT, p)
        if os.path.isfile(full):
            try:
                return Image.open(full).convert("RGB")
            except Exception:
                continue
    return None

def face_crop(img, target_w, target_h):
    return ImageOps.fit(img, (int(target_w), int(target_h)),
                        method=Image.LANCZOS, centering=(0.5, 0.25))

def draw_photo(c, img, x, y, w, h):
    if img is None:
        c.setFillColor(LIGHT)
        c.rect(x, y, w, h, stroke=0, fill=1)
        c.setFillColor(GREY)
        c.setFont("Helvetica", 7)
        c.drawCentredString(x + w / 2, y + h / 2, "NO PHOTO")
        return
    crop = face_crop(img, w, h)
    c.drawImage(ImageReader(crop), x, y, w, h, mask=None)

def qr_reader(text):
    qr = qrcode.QRCode(border=1, box_size=4)
    qr.add_data(text)
    qr.make(fit=True)
    return ImageReader(qr.make_image(fill_color="black", back_color="white").convert("RGB"))

def draw_front(c, x, y, row):
    c.setFillColor(white)
    c.roundRect(x, y, CARD_W, CARD_H, 3 * mm, stroke=1, fill=1)
    # Header band
    c.setFillColor(NAVY)
    c.rect(x, y + CARD_H - 12 * mm, CARD_W, 12 * mm, stroke=0, fill=1)
    c.setFillColor(AMBER)
    c.rect(x, y + CARD_H - 12.8 * mm, CARD_W, 0.8 * mm, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 9)
    c.drawString(x + 4 * mm, y + CARD_H - 8 * mm, "MULUNGUSHI UNIVERSITY")
    c.setFont("Helvetica", 6.5)
    c.drawString(x + 4 * mm, y + CARD_H - 11 * mm, "Student Identity Card")
    # Photo
    pw, ph = 22 * mm, 28 * mm
    px = x + CARD_W - pw - 4 * mm
    py = y + 6 * mm
    img = resolve_photo(row.get("photo_path", ""))
    draw_photo(c, img, px, py, pw, ph)
    c.setStrokeColor(NAVY)
    c.setLineWidth(0.6)
    c.rect(px, py, pw, ph, stroke=1, fill=0)
    # Details
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 9.5)
    c.drawString(x + 4 * mm, y + 38 * mm, (row.get("full_name", "") or "")[:28])
    c.setFillColor(GREY)
    c.setFont("Helvetica", 6.5)
    c.drawString(x + 4 * mm, y + 34 * mm, "Student ID")
    c.setFillColor(black)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(x + 4 * mm, y + 30 * mm, row.get("student_id", ""))
    c.setFillColor(GREY)
    c.setFont("Helvetica", 6.5)
    c.drawString(x + 4 * mm, y + 26 * mm, "Program")
    c.setFillColor(black)
    c.setFont("Helvetica", 8)
    c.drawString(x + 4 * mm, y + 22 * mm, (row.get("program", "") or "")[:28])
    c.setFillColor(GREY)
    c.setFont("Helvetica", 6.5)
    c.drawString(x + 4 * mm, y + 18 * mm, "Year")
    c.setFillColor(black)
    c.setFont("Helvetica", 8)
    c.drawString(x + 4 * mm, y + 14 * mm, str(row.get("year", "")))
    c.setFillColor(GREY)
    c.setFont("Helvetica", 6.5)
    c.drawString(x + 4 * mm, y + 10 * mm, "Valid until")
    c.setFillColor(AMBER)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(x + 4 * mm, y + 6 * mm, str(row.get("valid_until", "")))
    # QR
    qr_text = f"MU-ID:{row.get('student_id','')}|{row.get('full_name','')}"
    c.drawImage(qr_reader(qr_text), x + 4 * mm, y + 2.5 * mm, 14 * mm, 14 * mm)

def draw_back(c, x, y, row):
    c.setFillColor(LIGHT)
    c.roundRect(x, y, CARD_W, CARD_H, 3 * mm, stroke=1, fill=1)
    c.setFillColor(NAVY)
    c.rect(x, y + CARD_H - 9 * mm, CARD_W, 9 * mm, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(x + 4 * mm, y + CARD_H - 6.5 * mm, "TERMS OF USE")
    c.setFillColor(black)
    c.setFont("Helvetica", 6)
    lines = [
        "1. This card remains property of Mulungushi University.",
        "2. Must be presented on request by University staff.",
        "3. If found, return to Registrar's Office, Mulungushi",
        "   University, Kabwe, Zambia.",
        "4. Misuse or falsification is a disciplinary offence.",
    ]
    ty = y + CARD_H - 14 * mm
    for ln in lines:
        c.drawString(x + 4 * mm, ty, ln)
        ty -= 3.6 * mm
    # Signature / date lines
    c.setStrokeColor(GREY)
    c.setLineWidth(0.4)
    c.line(x + 4 * mm, y + 14 * mm, x + 34 * mm, y + 14 * mm)
    c.setFillColor(GREY)
    c.setFont("Helvetica", 5.5)
    c.drawString(x + 4 * mm, y + 11.5 * mm, "Registrar")
    c.line(x + 40 * mm, y + 14 * mm, x + 68 * mm, y + 14 * mm)
    c.drawString(x + 40 * mm, y + 11.5 * mm, "Date issued")
    # Designer credit strip
    c.setFillColor(NAVY)
    c.rect(x, y, CARD_W, 6 * mm, stroke=0, fill=1)
    c.setFillColor(AMBER)
    c.setFont("Helvetica-Bold", 5.6)
    c.drawCentredString(x + CARD_W / 2, y + 2.2 * mm, CREDIT)

def load_rows():
    rows = []
    if not os.path.isfile(CSV_PATH):
        return rows
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append(r)
    return rows

def main():
    rows = load_rows()
    if not rows:
        print("No rows found in", CSV_PATH)
        return
    print(f"Loaded {len(rows)} students")
    c = canvas.Canvas(OUT_PDF, pagesize=A4)
    page_w, page_h = A4
    idx = 0
    while idx < len(rows):
        for r_i in range(ROWS):
            for col_i in range(COLS):
                if idx >= len(rows):
                    break
                row = rows[idx]
                x = MARGIN + col_i * (CARD_W + 5 * mm)
                y_top = page_h - MARGIN - (r_i + 1) * (CARD_H + 2 * mm)
                draw_front(c, x, y_top, row)
                y_back = y_top - (CARD_H + 2 * mm)
                draw_back(c, x, y_back, row)
                idx += 1
        c.showPage()
    c.save()
    print("Wrote:", OUT_PDF)

if __name__ == "__main__":
    main()
