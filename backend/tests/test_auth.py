import pytest


def test_login_success(client, admin_user):
    response = client.post(
        "/api/v1/auth/login",
        json={"username_or_email": "admin_tester", "password": "AdminPass123!"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["role"] == "admin"
    assert data["username"] == "admin_tester"


def test_login_invalid_password(client, admin_user):
    response = client.post(
        "/api/v1/auth/login",
        json={"username_or_email": "admin_tester", "password": "WrongPassword"}
    )
    assert response.status_code == 401
    assert "incorrect" in response.json()["detail"].lower()


def test_login_nonexistent_user(client):
    response = client.post(
        "/api/v1/auth/login",
        json={"username_or_email": "nobody@test.com", "password": "password"}
    )
    assert response.status_code == 401


def test_get_me_endpoint(client, admin_headers):
    response = client.get("/api/v1/auth/me", headers=admin_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "admin_tester"
    assert data["role"] == "admin"


def test_get_me_unauthorized(client):
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401


def test_student_cannot_access_admin_endpoints(client, student_headers):
    response = client.get("/api/v1/students/", headers=student_headers)
    assert response.status_code == 403
