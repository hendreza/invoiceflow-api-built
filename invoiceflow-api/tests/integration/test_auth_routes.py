def test_register_and_login(client):
    register_response = client.post(
        "/api/auth/register",
        json={
            "email": "user@example.com",
            "full_name": "Example User",
            "password": "password123",
        },
    )
    assert register_response.status_code == 200
    assert register_response.json()["success"] is True

    login_response = client.post(
        "/api/auth/login",
        json={"email": "user@example.com", "password": "password123"},
    )
    assert login_response.status_code == 200
    assert login_response.json()["data"]["access_token"]
