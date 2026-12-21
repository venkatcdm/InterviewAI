"""Creates samples/sample_resume.pdf for trying the app without your own resume."""
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

LINES = [
    ("Helvetica-Bold", 16, "Priya Sharma - Backend Developer"),
    ("Helvetica", 10, "priya@example.com | github.com/priya"),
    ("Helvetica-Bold", 12, "Skills"),
    ("Helvetica", 10, "Python, FastAPI, Django, PostgreSQL, Redis, Docker, Git, REST API, AWS"),
    ("Helvetica-Bold", 12, "Projects"),
    ("Helvetica", 10, "Food Delivery API - FastAPI + PostgreSQL backend serving 5k daily orders, Redis caching."),
    ("Helvetica", 10, "Job Portal - Django web app with search, resume upload and email alerts, deployed on AWS."),
    ("Helvetica-Bold", 12, "Education"),
    ("Helvetica", 10, "B.E. Computer Science, 2025 - CGPA 8.4"),
]

out = Path(__file__).with_name("sample_resume.pdf")
c = canvas.Canvas(str(out), pagesize=A4)
y = 800
for font, size, text in LINES:
    c.setFont(font, size)
    c.drawString(60, y, text)
    y -= 26 if size > 10 else 18
c.save()
print(out)
