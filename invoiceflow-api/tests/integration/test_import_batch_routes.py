def test_import_invoice_excel(client, auth_headers):
    with open("input/invoice.xlsx", "rb") as invoice_file:
        response = client.post(
            "/api/import-batches/invoices",
            headers=auth_headers,
            files={"file": ("invoice.xlsx", invoice_file, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")},
        )

    assert response.status_code == 200
    data = response.json()["data"]
    assert data["total_rows"] >= 1
    assert data["successful_rows"] >= 1
