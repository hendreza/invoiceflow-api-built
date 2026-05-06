from datetime import datetime
from pathlib import Path
from uuid import uuid4

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def generate_invoice_pdf(invoice, output_dir: str) -> Path:
    """Generate a simple professional PDF invoice from an InvoiceModel."""

    Path(output_dir).mkdir(parents=True, exist_ok=True)
    file_name = f"invoice_{invoice.invoice_number}_{uuid4().hex[:8]}.pdf".replace("/", "-")
    file_path = Path(output_dir) / file_name

    document = SimpleDocTemplate(str(file_path), pagesize=A4, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("Invoice", styles["Title"]))
    story.append(Spacer(1, 16))

    customer = invoice.customer
    customer_name = customer.name if customer else "Unknown Customer"
    customer_email = customer.email if customer else ""
    customer_address = customer.billing_address if customer else ""

    invoice_details = [
        ["Invoice Number", invoice.invoice_number],
        ["Invoice Date", invoice.invoice_date.isoformat() if invoice.invoice_date else ""],
        ["Due Date", invoice.due_date.isoformat() if invoice.due_date else ""],
        ["Status", invoice.status],
        ["Generated At", datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")],
    ]
    customer_details = [
        ["Bill To", customer_name],
        ["Email", customer_email],
        ["Address", customer_address or "-"],
    ]

    story.append(Paragraph("Customer", styles["Heading2"]))
    story.append(Table(customer_details, colWidths=[110, 360]))
    story.append(Spacer(1, 16))

    story.append(Paragraph("Invoice Details", styles["Heading2"]))
    story.append(Table(invoice_details, colWidths=[110, 360]))
    story.append(Spacer(1, 20))

    table_data = [["Description", "Qty", "Unit Price", "Tax %", "Discount", "Line Total"]]
    for item in invoice.items:
        table_data.append(
            [
                item.description,
                f"{item.quantity:.2f}",
                f"{item.unit_price:.2f}",
                f"{item.tax_rate:.2f}",
                f"{item.discount:.2f}",
                f"{item.line_total:.2f}",
            ]
        )

    items_table = Table(table_data, colWidths=[190, 45, 75, 55, 70, 85])
    items_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    story.append(Paragraph("Items", styles["Heading2"]))
    story.append(items_table)
    story.append(Spacer(1, 20))

    totals_table = Table(
        [
            ["Subtotal", f"{invoice.subtotal:.2f}"],
            ["Tax", f"{invoice.tax_total:.2f}"],
            ["Discount", f"{invoice.discount_total:.2f}"],
            ["Grand Total", f"{invoice.grand_total:.2f}"],
        ],
        colWidths=[390, 100],
    )
    totals_table.setStyle(
        TableStyle(
            [
                ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
                ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
                ("LINEABOVE", (0, -1), (-1, -1), 1, colors.black),
            ]
        )
    )
    story.append(totals_table)

    if invoice.notes:
        story.append(Spacer(1, 20))
        story.append(Paragraph("Notes", styles["Heading2"]))
        story.append(Paragraph(invoice.notes, styles["Normal"]))

    document.build(story)
    return file_path
