# ============================================================
# CivicDesign ZM - Student ID Card Generator (v4.1)
# Author: Kelvin Mwape  |  0772 662 225  |  mwapekelvin18@gmail.com
# v4.1 changes:
#   - header band 10.5 mm so name has clear air below amber rule
#   - QR shrunk to 9.5 mm and nudged lower for breathing room
#   - name placed at y + 37.5 mm; fields re-balanced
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

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CSV_PATH = os.path.join(ROOT, "automation", "data", "students.csv")
OUT_DIR = os.path.join(ROOT, "exports", "idcards")
OUT_PDF = os.path.join(OUT_DIR, "student_id_cards.pdf")
FALLBACK_PHOTO = os.path.join(ROOT, "assets", "photos", "kelvin_portrait.jpg")
os.makedirs(OUT_DIR, exist_ok=True)

NAVY = HexColor("#0B2545")
AMBER = HexColor("#F4A300")
LIGHT = HexColor("#F2F4F7")
GREY = HexColor("#5A6472")

CARD_W = 85.6 * mm
CARD_H = 54.0 * mm
COLS = 2
ROWS = 4
MARGIN = 10 * mm

CREDIT = "Designed by Kelvin Mwape  |  0772 662 225  |  mwapekelvin18@gmail.com"


def resolve_photo(path):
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
    c.drawImage(ImageReader(face_crop(img, w, h)), x, y, w, h, mask=None)


def qr_reader(text):
    qr = qrcode.QRCode(border=1, box_size=4)
    qr.add_data(text)
    qr.make(fit=True)
    return ImageReader(qr.make_image(fill_color="black", back_color="white").convert("RGB"))


def field(c, x, y, label, value, value_color=black, value_font="Helvetica-Bold", value_size=8):
    c.setFillColor(GREY)
    c.setFont("Helvetica", 5.5)
    c.drawString(x, y, label)
    c.setFillColor(value_color)
    c.setFont(value_font, value_size)
    c.drawString(x, y - 3.2 * mm, value)


def draw_front(c, x, y, row):
    # Base
    c.setFillColor(white)
    c.roundRect(x, y, CARD_W, CARD_H, 3 * mm, stroke=1, fill=1)

    # Header band (slightly shorter for breathing room)
    HEADER_H = 10.5 * mm
    c.setFillColor(NAVY)
    c.rect(x, y + CARD_H - HEADER_H, CARD_W, HEADER_H, stroke=0, fill=1)
    c.setFillColor(AMBER)
    c.rect(x, y + CARD_H - HEADER_H - 0.8 * mm, CARD_W, 0.8 * mm, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(x + 4 * mm, y + CARD_H - 6.5 * mm, "MULUNGUSHI UNIVERSITY")
    c.setFont("Helvetica", 6)
    c.drawString(x + 4 * mm, y + CARD_H - 9.4 * mm, "Student Identity Card")

    # Photo (right)
    pw, ph = 22 * mm, 28 * mm
    px = x + CARD_W - pw - 4 * mm
    py = y + 8 * mm
    draw_photo(c, resolve_photo(row.get("photo_path", "")), px, py, pw, ph)
    c.setStrokeColor(NAVY)
    c.setLineWidth(0.6)
    c.rect(px, py, pw, ph, stroke=1, fill=0)

    # Name — clear air below amber rule
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 9.5)
    c.drawString(x + 4 * mm, y + 37.5 * mm, (row.get("full_name", "") or "")[:24])

    # Left column, tighter rhythm
    lx = x + 4 * mm
    field(c, lx, y + 33.5 * mm, "STUDENT ID", row.get("student_id", ""), value_size=8.5)
    field(c, lx, y + 26.5 * mm, "NRC",        row.get("nrc", "") or "-", value_size=8)
    field(c, lx, y + 20.0 * mm, "PROGRAM",    (row.get("program", "") or "")[:22],
          value_font="Helvetica", value_size=7.5)

    # Year + valid-until side by side
    field(c, x + 4 * mm,  y + 14.0 * mm, "YEAR",        str(row.get("year", "")), value_size=7.5)
    field(c, x + 22 * mm, y + 14.0 * mm, "VALID UNTIL", str(row.get("valid_until", "")),
          value_color=AMBER, value_size=7.5)

    # QR bottom-left, 9.5 mm with air above
    qr_text = f"MU-ID:{row.get('student_id','')}|{row.get('full_name','')}"
    c.drawImage(qr_reader(qr_text), x + 4 * mm, y + 2.2 * mm, 9.5 * mm, 9.5 * mm)


def draw_back(c, x, y, row):
    c.setFillColor(LIGHT)
    c.roundRect(x, y, CARD_W, CARD_H, 3 * mm, stroke=0, fill=1)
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
    c.setStrokeColor(GREY)
    c.setLineWidth(0.4)
    c.line(x + 4 * mm, y + 14 * mm, x + 34 * mm, y + 14 * mm)
    c.setFillColor(GREY)
    c.setFont("Helvetica", 5.5)
    c.drawString(x + 4 * mm, y + 11.5 * mm, "Registrar")
    c.line(x + 40 * mm, y + 14 * mm, x + 68 * mm, y + 14 * mm)
    c.drawString(x + 40 * mm, y + 11.5 * mm, "Date issued")
    # Credit strip
    c.setFillColor(NAVY)
    c.rect(x, y, CARD_W, 6 * mm, stroke=0, fill=1)
    c.setFillColor(AMBER)
    c.setFont("Helvetica-Bold", 5.2)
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
    _, page_h = A4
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
