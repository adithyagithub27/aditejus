"""Builds the made-up demo files for the Part A recordings (no real people or companies)."""
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from PIL import Image, ImageDraw, ImageFont
import csv, os

# 1. A two-page made-up leave policy PDF
c = canvas.Canvas("greenleaf_leave_policy.pdf", pagesize=A4)
pages = [
    ["Greenleaf Foods (made-up company) - Leave Policy 2026", "",
     "1. Annual leave: 24 days per calendar year, credited 2 days per month.",
     "2. Half days count as 0.5 days.",
     "3. Leave of more than 3 days in a row: apply 2 weeks in advance.",
     "4. Sick leave: 8 days per year. Doctor's note needed after 2 days."],
    ["Page 2 - Carry-over and encashment", "",
     "5. Up to 6 unused annual leave days carry into the next year.",
     "6. Carried days above 6 lapse on 31 March.",
     "7. Encashment: up to 10 days can be encashed when you leave the company.",
     "8. Questions: write to hr@greenleaf.example"],
]
for lines in pages:
    y = 800
    for i, line in enumerate(lines):
        c.setFont("Helvetica-Bold" if i == 0 else "Helvetica", 13 if i == 0 else 11)
        c.drawString(60, y, line); y -= 24
    c.showPage()
c.save()

# 2. A made-up sales spreadsheet (CSV)
rows = [["region", "month", "orders", "revenue_usd"],
        ["North", "2026-07", 410, 123000], ["North", "2026-08", 455, 136100], ["North", "2026-09", 470, 140500],
        ["South", "2026-07", 520, 161000], ["South", "2026-08", 600, 185000], ["South", "2026-09", 690, 214000],
        ["East", "2026-07", 300, 87000], ["East", "2026-08", 290, 84500], ["East", "2026-09", 310, 90200],
        ["West", "2026-07", 480, 150000], ["West", "2026-08", 470, 147000], ["West", "2026-09", 505, 159000]]
with open("sales_q3_made_up.csv", "w", newline="") as f:
    csv.writer(f).writerows(rows)

# 3. A screenshot-like image of an Excel VLOOKUP #N/A problem
img = Image.new("RGB", (900, 330), "white")
d = ImageDraw.Draw(img)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
mono = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 17)
d.rectangle([0, 0, 900, 40], fill="#e8f0e8")
d.text((12, 10), "fx  =VLOOKUP(E2, A2:B6, 2, TRUE)", font=mono, fill="black")
cols = [10, 160, 330, 500, 680]
heads = ["A: Emp ID", "B: Name", "", "E: Find ID", "F: Result"]
data = [["E104", "Sara", "", "E107 ", "#N/A"], ["E101", "Leo", "", "", ""], ["E107", "Lin", "", "", ""],
        ["E102", "Omar", "", "", ""], ["E110", "Farah", "", "", ""]]
y = 55
for i, h in enumerate(heads):
    d.text((cols[i], y), h, font=font, fill="#333")
for r in data:
    y += 44
    d.line([0, y - 6, 900, y - 6], fill="#ddd")
    for i, v in enumerate(r):
        d.text((cols[i], y), v, font=font, fill="red" if v == "#N/A" else "black")
img.save("excel_vlookup_error_made_up.png")

# 4. Rough meeting notes and a rough resume (text)
open("meeting_notes_made_up.txt", "w").write(
    "standup 12 nov - leo: checkout page still slow, will check db query by thu. "
    "maya: dec ads budget 4k approved, need creatives by 20th. sara on leave 14-15. "
    "omar - client brightloom textiles wants sales tax on every invoice line, omar to send sample by mon. "
    "next review friday 4pm\n")
open("resume_rough_made_up.txt", "w").write(
    "Name: Ana (made-up). BA Business 2025, Riverton College. "
    "did internship at an accounting firm 3 months - helped with sales tax filings for 12 clients, made excel sheets. "
    "college festival treasurer, handled $5,000 budget. know quickbooks, excel (vlookup, pivot), bit of python. "
    "want: junior accounts / data analyst job\n")
NOTES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "part14_capstone", "notes")
open("accounting_notes_made_up.md", "w").write(open(os.path.join(NOTES, "accounting_basics.md")).read()
    + "\n" + open(os.path.join(NOTES, "vat_basics.md")).read())
print("done")
