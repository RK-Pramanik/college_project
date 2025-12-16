from reportlab.pdfgen import canvas
from django.conf import settings
import os

def generate_bill_pdf(order, items):
    file_path = os.path.join(settings.MEDIA_ROOT, f"bill_{order.id}.pdf")
    c = canvas.Canvas(file_path)

    c.setFont("Helvetica", 12)
    c.drawString(200, 800, "CANTEEN ORDER BILL")

    y = 760
    total = 0

    for item in items:
        text = f"{item.food.name} - ₹{item.food.price}"
        c.drawString(100, y, text)
        total += item.food.price
        y -= 20

    c.drawString(100, y-20, f"TOTAL AMOUNT: ₹{total}")
    c.save()

    return file_path
