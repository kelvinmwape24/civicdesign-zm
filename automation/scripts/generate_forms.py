# ============================================================
# CivicDesign ZM - Forms, Receipts & Queue Tickets (v1)
# Author: Kelvin Mwape  |  0772 662 225  |  mwapekelvin18@gmail.com
# Output:
#   exports/forms/registration_form.pdf  (A4 portrait, 1 page)
#   exports/forms/receipt_A5.pdf         (A5 portrait, 1 page)
#   exports/forms/queue_ticket.pdf       (80mm thermal strip, 3 tickets)
#   assets/forms/<slug>.svg              (editable sources)
# ============================================================

import os
from reportlab.lib.pagesizes import A4, A5
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white, black

try:
    import cairosvg
except Exception:
    cairosvg = None

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_DIR = os.path.join(ROOT, "exports", "forms")
SVG_DIR = os.path.join(ROOT, "assets", "forms")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(SVG_DIR, exist_ok=True)

NAVY  = HexColor("#0B2545")
AMBER = HexColor("#F4A300")
GREEN = HexColor("#0E7C42")
RED   = HexColor("#C8302E")
SLATE = HexColor("#334155")
LIGHT = HexColor("#F2F4F7")
GREY  = HexColor("#64748B")
INK   = HexColor("#0B0B0B")

CREDIT = "Designed by Kelvin Mwape  |  0772 662 225  |  mwapekelvin18@gmail.com  |  Kabwe, Zambia"

# ---------- Helpers ----------
def dotted_line(c, x1, y1, x2, y2, color=GREY, width=0.5):
    c.setStrokeColor(color)
    c.setLineWidth(width)
    c.setDash(1, 2)
    c.line(x1, y1, x2, y2)
    c.setDash()


def label_value(c, x, y, label, value="", width=80 * mm, label_size=8, value_size=9):
    c.setFillColor(SLATE)
    c.setFont("Helvetica", label_size)
    c.drawString(x, y, label)
    dotted_line(c, x, y - 2 * mm, x + width, y - 2 * mm)
    if value:
        c.setFillColor(INK)
        c.setFont("Helvetica", value_size)
        c.drawString(x + 2 * mm, y - 5 * mm, value)


def checkbox(c, x, y, label, size=3.5 * mm):
    c.setStrokeColor(SLATE)
    c.setLineWidth(0.6)
    c.rect(x, y, size, size, stroke=1, fill=0)
    c.setFillColor(INK)
    c.setFont("Helvetica", 9)
    c.drawString(x + size + 2 * mm, y + 0.6 * mm, label)


def credit_strip(c, x, y, width, color=NAVY, text_color=AMBER, font_size=6.5, height=5 * mm):
    c.setFillColor(color)
    c.rect(x, y, width, height, stroke=0, fill=1)
    c.setFillColor(text_color)
    c.setFont("Helvetica-Bold", font_size)
    c.drawCentredString(x + width / 2, y + height / 2 - font_size * 0.35, CREDIT)


# ---------- 1. A4 Registration Form ----------
def build_registration_form():
    pdf_path = os.path.join(OUT_DIR, "registration_form.pdf")
    c = canvas.Canvas(pdf_path, pagesize=A4)
    c.setTitle("CivicDesign ZM - Registration Form")
    c.setAuthor("Kelvin Mwape")
    page_w, page_h = A4
    margin = 15 * mm

    # Header band
    c.setFillColor(NAVY)
    c.rect(0, page_h - 30 * mm, page_w, 30 * mm, stroke=0, fill=1)
    c.setFillColor(AMBER)
    c.rect(0, page_h - 31 * mm, page_w, 1 * mm, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(margin, page_h - 14 * mm, "REGISTRATION FORM")
    c.setFont("Helvetica", 9)
    c.drawString(margin, page_h - 20 * mm, "Fomu ya Kulembesha  |  Fomu ya Kulembetsa")
    c.setFont("Helvetica-Bold", 10)
    c.drawRightString(page_w - margin, page_h - 14 * mm, "No. ____________")
    c.setFont("Helvetica", 8)
    c.drawRightString(page_w - margin, page_h - 20 * mm, "Date: ____ / ____ / 2026")

    # Section A — Personal
    y = page_h - 42 * mm
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(margin, y, "SECTION A — PERSONAL DETAILS")
    c.setStrokeColor(NAVY); c.setLineWidth(0.8)
    c.line(margin, y - 1.5 * mm, page_w - margin, y - 1.5 * mm)

    y -= 10 * mm
    label_value(c, margin, y, "Full Name  /  Ishina Lyonse  /  Dzina Lonse", width=175 * mm)
    y -= 12 * mm
    label_value(c, margin, y, "NRC Number", width=85 * mm)
    label_value(c, margin + 95 * mm, y, "Date of Birth (DD / MM / YYYY)", width=80 * mm)
    y -= 12 * mm
    label_value(c, margin, y, "Phone Number", width=85 * mm)
    label_value(c, margin + 95 * mm, y, "Email", width=80 * mm)
    y -= 12 * mm
    label_value(c, margin, y, "Physical Address", width=175 * mm)

    # Section B — Programme / Service
    y -= 12 * mm
    c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 11)
    c.drawString(margin, y, "SECTION B — SERVICE / PROGRAMME")
    c.setStrokeColor(NAVY); c.setLineWidth(0.8)
    c.line(margin, y - 1.5 * mm, page_w - margin, y - 1.5 * mm)

    y -= 10 * mm
    c.setFillColor(SLATE); c.setFont("Helvetica", 9)
    c.drawString(margin, y, "Tick one:")
    checkbox(c, margin + 20 * mm, y - 0.5 * mm, "Outpatients / Clinic")
    checkbox(c, margin + 70 * mm, y - 0.5 * mm, "Student Registration")
    checkbox(c, margin + 130 * mm, y - 0.5 * mm, "Other")

    y -= 12 * mm
    label_value(c, margin, y, "Programme / Department", width=175 * mm)
    y -= 12 * mm
    label_value(c, margin, y, "Year of Study / Visit Reason", width=85 * mm)
    label_value(c, margin + 95 * mm, y, "Referred By (optional)", width=80 * mm)

    # Section C — Declaration
    y -= 14 * mm
    c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 11)
    c.drawString(margin, y, "SECTION C — DECLARATION")
    c.setStrokeColor(NAVY); c.setLineWidth(0.8)
    c.line(margin, y - 1.5 * mm, page_w - margin, y - 1.5 * mm)

    y -= 8 * mm
    c.setFillColor(INK); c.setFont("Helvetica", 8.5)
    text = c.beginText(margin, y)
    text.setLeading(11)
    text.textLine("I confirm the information above is true and correct. I agree to the terms of use, including")
    text.textLine("data processing for administration, and confirm I will present a valid ID when requested.")
    text.textLine("I understand that false information may result in cancellation of service or registration.")
    c.drawText(text)

    y -= 28 * mm
    dotted_line(c, margin, y, margin + 85 * mm, y)
    c.setFillColor(SLATE); c.setFont("Helvetica", 8)
    c.drawString(margin, y - 4 * mm, "Signature of Applicant")
    dotted_line(c, margin + 95 * mm, y, margin + 175 * mm, y)
    c.drawString(margin + 95 * mm, y - 4 * mm, "Date")

    # Office use box (bottom)
    box_y = margin + 18 * mm
    box_h = 28 * mm
    c.setStrokeColor(NAVY); c.setLineWidth(0.8)
    c.setFillColor(LIGHT)
    c.rect(margin, box_y, page_w - 2 * margin, box_h, stroke=1, fill=1)
    c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 9)
    c.drawString(margin + 3 * mm, box_y + box_h - 6 * mm, "FOR OFFICE USE ONLY")
    c.setFillColor(SLATE); c.setFont("Helvetica", 8)
    c.drawString(margin + 3 * mm, box_y + box_h - 13 * mm, "Received by:  ____________________")
    c.drawString(margin + 95 * mm, box_y + box_h - 13 * mm, "Date received:  ____ / ____ / 2026")
    c.drawString(margin + 3 * mm, box_y + box_h - 20 * mm, "Notes:  _________________________________________________________________")

    # Credit strip at bottom
    credit_strip(c, margin, margin, page_w - 2 * margin, NAVY, AMBER, 6.5, 5 * mm)

    c.save()
    print("Wrote", pdf_path)


# ---------- 2. A5 Receipt ----------
def build_receipt():
    pdf_path = os.path.join(OUT_DIR, "receipt_A5.pdf")
    c = canvas.Canvas(pdf_path, pagesize=A5)
    c.setTitle("CivicDesign ZM - Receipt")
    c.setAuthor("Kelvin Mwape")
    page_w, page_h = A5
    margin = 10 * mm

    # Header
    c.setFillColor(NAVY)
    c.rect(0, page_h - 18 * mm, page_w, 18 * mm, stroke=0, fill=1)
    c.setFillColor(AMBER)
    c.rect(0, page_h - 19 * mm, page_w, 1 * mm, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(margin, page_h - 8 * mm, "OFFICIAL RECEIPT")
    c.setFont("Helvetica", 8)
    c.drawString(margin, page_h - 13 * mm, "Risiti ya Boma  |  Risiti ya Boma")
    c.setFont("Helvetica-Bold", 10)
    c.drawRightString(page_w - margin, page_h - 8 * mm, "No. 000123")

    # Date + From
    y = page_h - 28 * mm
    label_value(c, margin, y, "Date", width=45 * mm)
    label_value(c, margin + 50 * mm, y, "Received From", width=page_w - 2 * margin - 50 * mm)

    # Items table
    y -= 14 * mm
    c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 9)
    c.drawString(margin, y, "DESCRIPTION")
    c.drawString(page_w - margin - 30 * mm, y, "AMOUNT (K)")
    c.setStrokeColor(NAVY); c.setLineWidth(0.8)
    c.line(margin, y - 1.5 * mm, page_w - margin, y - 1.5 * mm)

    for i in range(5):
        y -= 8 * mm
        dotted_line(c, margin, y, page_w - margin, y)

    # Totals
    y -= 10 * mm
    c.setFillColor(SLATE); c.setFont("Helvetica-Bold", 9)
    c.drawString(margin, y, "Subtotal:")
    dotted_line(c, page_w - margin - 40 * mm, y - 1.5 * mm, page_w - margin, y - 1.5 * mm)
    y -= 7 * mm
    c.drawString(margin, y, "Total:")
    c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 11)
    dotted_line(c, page_w - margin - 40 * mm, y - 1.5 * mm, page_w - margin, y - 1.5 * mm)

    y -= 10 * mm
    c.setFillColor(SLATE); c.setFont("Helvetica", 8)
    c.drawString(margin, y, "Payment method:    ")
    checkbox(c, margin + 30 * mm, y - 0.5 * mm, "Cash")
    checkbox(c, margin + 50 * mm, y - 0.5 * mm, "Mobile Money")
    checkbox(c, margin + 80 * mm, y - 0.5 * mm, "Bank")

    y -= 14 * mm
    dotted_line(c, margin, y, margin + 50 * mm, y)
    c.setFillColor(SLATE); c.setFont("Helvetica", 7.5)
    c.drawString(margin, y - 4 * mm, "Signature (Cashier)")
    dotted_line(c, margin + 55 * mm, y, page_w - margin, y)
    c.drawString(margin + 55 * mm, y - 4 * mm, "Official Stamp")

    # Credit strip
    credit_strip(c, margin, margin, page_w - 2 * margin, NAVY, AMBER, 5.4, 4.5 * mm)

    c.save()
    print("Wrote", pdf_path)


# ---------- 3. 80mm thermal queue ticket strip (3 tickets per page) ----------
def build_queue_ticket():
    pdf_path = os.path.join(OUT_DIR, "queue_ticket.pdf")
    c = canvas.Canvas(pdf_path, pagesize=(80 * mm, 200 * mm))
    c.setTitle("CivicDesign ZM - Queue Ticket")
    c.setAuthor("Kelvin Mwape")
    ticket_w = 80 * mm
    ticket_h = 60 * mm

    for idx in range(3):
        base_y = 200 * mm - (idx + 1) * ticket_h - idx * 3 * mm

        # outer border
        c.setStrokeColor(GREY); c.setLineWidth(0.4); c.setDash(1, 2)
        c.rect(2 * mm, base_y, ticket_w - 4 * mm, ticket_h, stroke=1, fill=0)
        c.setDash()

        # header
        c.setFillColor(NAVY)
        c.rect(2 * mm, base_y + ticket_h - 12 * mm, ticket_w - 4 * mm, 12 * mm, stroke=0, fill=1)
        c.setFillColor(AMBER)
        c.rect(2 * mm, base_y + ticket_h - 12.6 * mm, ticket_w - 4 * mm, 0.6 * mm, stroke=0, fill=1)
        c.setFillColor(white)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(5 * mm, base_y + ticket_h - 5.5 * mm, "QUEUE TICKET")
        c.setFont("Helvetica", 7)
        c.drawString(5 * mm, base_y + ticket_h - 10 * mm, "Tikiti ya Mzere")

        # big number
        c.setFillColor(AMBER)
        c.setFont("Helvetica-Bold", 44)
        c.drawCentredString(ticket_w / 2, base_y + ticket_h - 30 * mm, f"A-{101 + idx}")

        # details
        c.setFillColor(INK); c.setFont("Helvetica-Bold", 8)
        c.drawString(5 * mm, base_y + 20 * mm, "Department:")
        c.setFont("Helvetica", 8)
        c.drawString(30 * mm, base_y + 20 * mm, "Outpatients / Clinic")
        c.setFont("Helvetica-Bold", 8)
        c.drawString(5 * mm, base_y + 15 * mm, "Date:")
        c.setFont("Helvetica", 8)
        c.drawString(30 * mm, base_y + 15 * mm, "____ / ____ / 2026   ____:____")
        c.setFont("Helvetica-Bold", 8)
        c.drawString(5 * mm, base_y + 10 * mm, "Now serving:")
        c.setFont("Helvetica", 8)
        c.drawString(30 * mm, base_y + 10 * mm, "Please wait for your number.")

        # credit strip
        c.setFillColor(NAVY)
        c.rect(2 * mm, base_y, ticket_w - 4 * mm, 5 * mm, stroke=0, fill=1)
        c.setFillColor(AMBER); c.setFont("Helvetica-Bold", 4.4)
        c.drawCentredString(ticket_w / 2, base_y + 1.6 * mm,
                            "Designed by Kelvin Mwape  |  0772 662 225  |  mwapekelvin18@gmail.com")

        # cut line
        if idx < 2:
            c.setStrokeColor(GREY); c.setDash(2, 2); c.setLineWidth(0.3)
            c.line(0, base_y - 1.5 * mm, ticket_w, base_y - 1.5 * mm)
            c.setDash()

    c.save()
    print("Wrote", pdf_path)


# ---------- SVG sources ----------
def make_svg_registration():
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297">
  <rect x="0" y="0" width="210" height="297" fill="#FFFFFF"/>
  <rect x="0" y="0" width="210" height="30" fill="#0B2545"/>
  <rect x="0" y="30" width="210" height="1" fill="#F4A300"/>
  <text x="15" y="18" font-family="Helvetica,Arial" font-weight="700" font-size="7" fill="#FFFFFF">REGISTRATION FORM</text>
  <text x="15" y="24" font-family="Helvetica,Arial" font-size="3.2" fill="#FFFFFF">Fomu ya Kulembesha  |  Fomu ya Kulembetsa</text>
  <text x="15" y="50" font-family="Helvetica,Arial" font-weight="700" font-size="4.5" fill="#0B2545">SECTION A — PERSONAL DETAILS</text>
  <line x1="15" y1="52" x2="195" y2="52" stroke="#0B2545" stroke-width="0.4"/>
  <text x="15" y="62" font-family="Helvetica,Arial" font-size="3.2" fill="#334155">Full Name  /  Ishina Lyonse  /  Dzina Lonse</text>
  <line x1="15" y1="64" x2="195" y2="64" stroke="#64748B" stroke-width="0.25" stroke-dasharray="1,2"/>
  <rect x="15" y="277" width="180" height="5" fill="#0B2545"/>
  <text x="105" y="280" text-anchor="middle" font-family="Helvetica,Arial" font-weight="700" font-size="2.2" fill="#F4A300">Designed by Kelvin Mwape  |  0772 662 225  |  mwapekelvin18@gmail.com  |  Kabwe, Zambia</text>
</svg>'''
    with open(os.path.join(SVG_DIR, "registration_form.svg"), "w", encoding="utf-8") as f:
        f.write(svg)


def make_svg_receipt():
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="148mm" height="210mm" viewBox="0 0 148 210">
  <rect x="0" y="0" width="148" height="210" fill="#FFFFFF"/>
  <rect x="0" y="0" width="148" height="18" fill="#0B2545"/>
  <rect x="0" y="18" width="148" height="1" fill="#F4A300"/>
  <text x="10" y="10" font-family="Helvetica,Arial" font-weight="700" font-size="4.5" fill="#FFFFFF">OFFICIAL RECEIPT</text>
  <text x="10" y="15" font-family="Helvetica,Arial" font-size="2.8" fill="#FFFFFF">Risiti ya Boma  |  Risiti ya Boma</text>
  <rect x="10" y="195" width="128" height="4.5" fill="#0B2545"/>
  <text x="74" y="198" text-anchor="middle" font-family="Helvetica,Arial" font-weight="700" font-size="1.8" fill="#F4A300">Designed by Kelvin Mwape  |  0772 662 225  |  mwapekelvin18@gmail.com  |  Kabwe, Zambia</text>
</svg>'''
    with open(os.path.join(SVG_DIR, "receipt_A5.svg"), "w", encoding="utf-8") as f:
        f.write(svg)


def make_svg_queue():
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="80mm" height="60mm" viewBox="0 0 80 60">
  <rect x="0" y="0" width="80" height="60" fill="#FFFFFF" stroke="#64748B" stroke-width="0.3" stroke-dasharray="1,2"/>
  <rect x="0" y="0" width="80" height="12" fill="#0B2545"/>
  <rect x="0" y="12" width="80" height="0.6" fill="#F4A300"/>
  <text x="4" y="6" font-family="Helvetica,Arial" font-weight="700" font-size="3.2" fill="#FFFFFF">QUEUE TICKET</text>
  <text x="4" y="10" font-family="Helvetica,Arial" font-size="2.2" fill="#FFFFFF">Tikiti ya Mzere</text>
  <text x="40" y="40" text-anchor="middle" font-family="Helvetica,Arial" font-weight="700" font-size="16" fill="#F4A300">A-101</text>
  <rect x="0" y="55" width="80" height="5" fill="#0B2545"/>
  <text x="40" y="57.5" text-anchor="middle" font-family="Helvetica,Arial" font-weight="700" font-size="1.7" fill="#F4A300">Designed by Kelvin Mwape | 0772 662 225 | mwapekelvin18@gmail.com</text>
</svg>'''
    with open(os.path.join(SVG_DIR, "queue_ticket.svg"), "w", encoding="utf-8") as f:
        f.write(svg)


def main():
    build_registration_form()
    build_receipt()
    build_queue_ticket()
    make_svg_registration()
    make_svg_receipt()
    make_svg_queue()
    print("Wrote 3 SVG sources -> assets/forms/")

    if cairosvg:
        for name in ("registration_form", "receipt_A5", "queue_ticket"):
            try:
                src = os.path.join(SVG_DIR, name + ".svg")
                dst = os.path.join(OUT_DIR, name + ".png")
                cairosvg.svg2png(url=src, write_to=dst, output_width=1400)
            except Exception as e:
                print("PNG preview skipped:", name, e)


if __name__ == "__main__":
    main()
