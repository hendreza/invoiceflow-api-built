def test_create_and_list_customers(client, auth_headers):
    response = client.post(
        "/api/customers",
        headers=auth_headers,
        json={
            "name": "Sarah Jacobs",
            "email": "sarah@example.com",
            "phone": "0721234567",
            "billing_address": "Centurion",
        },
    )

    assert response.status_code == 200
    assert response.json()["data"]["email"] == "sarah@example.com"

    list_response = client.get("/api/customers", headers=auth_headers)
    assert list_response.status_code == 200
    assert list_response.json()["meta"]["total"] == 1
