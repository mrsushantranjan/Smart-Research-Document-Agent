from reportlab.pdfgen import canvas

def export_pdf(filename, content):
    c = canvas.Canvas(filename)
    for line in content.split("\n"):
        c.drawString(40, 800, line)
        c.translate(0, -15)
    c.save()
