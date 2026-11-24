import pytest


def test_create_student_success(client, admin_headers):
    payload = {
        "username": "newstudent",
        "email": "newstudent@test.com",
        "password": "Password123!",
        "student_id": "STU-2026-001",
        "full_name": "Alice Smith",
        "phone": "9123456780",
        "department": "Information Technology"
    }
    response = client.post("/api/v1/students/", json=payload, headers=admin_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "newstudent"
    assert data["student_id"] == "STU-2026-001"
    assert data["is_active"] is True


def test_create_duplicate_student_id_fails(client, admin_headers, student_user):
    payload = {
        "username": "anotheruser",
        "email": "another@test.com",
        "password": "Password123!",
        "student_id": "ROLL-101",  # Duplicate student_id from fixture
        "full_name": "Bob Duplicate"
    }
    response = client.post("/api/v1/students/", json=payload, headers=admin_headers)
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"].lower()


def test_search_and_list_students(client, admin_headers, student_user):
    response = client.get("/api/v1/students/?search=John", headers=admin_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1
    assert any(s["student_id"] == "ROLL-101" for s in data["students"])


def test_update_student(client, admin_headers, student_user):
    student_id = student_user.student_profile.id
    update_payload = {"full_name": "Updated John Doe", "department": "AI & Robotics"}
    response = client.put(f"/api/v1/students/{student_id}", json=update_payload, headers=admin_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Updated John Doe"
    assert data["department"] == "AI & Robotics"


def test_deactivate_student(client, admin_headers, student_user):
    student_id = student_user.student_profile.id
    response = client.delete(f"/api/v1/students/{student_id}", headers=admin_headers)
    assert response.status_code == 200
    assert "deactivated" in response.json()["message"].lower()
