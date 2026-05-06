def test_create_invoice_and_generate_pdf(client, auth_headers):
    customer_response = client.post(
        "/api/customers",
        headers=auth_headers,
        json={
            "name": "Sarah Jacobs",
            "email": "sarah@example.com",
            "phone": "0721234567",
            "billing_address": "Centurion",
        },
    )
    customer_id = customer_response.json()["data"]["id"]

    invoice_response = client.post(
        "/api/invoices",
        headers=auth_headers,
        json={
            "invoice_number": "INV-100",
            "customer_id": customer_id,
            "invoice_date": "2026-01-01",
            "due_date": "2026-01-31",
            "notes": "Test invoice",
            "items": [
                {
                    "description": "Consulting",
                    "quantity": "2",
                    "unit_price": "100",
                    "tax_rate": "15",
                    "discount": "0",
                }
            ],
        },
    )

    assert invoice_response.status_code == 200
    invoice = invoice_response.json()["data"]
    assert invoice["grand_total"] == "230.00"

    pdf_response = client.post(f"/api/invoices/{invoice['id']}/generate-pdf", headers=auth_headers)
    assert pdf_response.status_code == 200
    assert pdf_response.json()["data"]["file_type"] == "pdf"
