from datetime import datetime, timezone, timedelta
import pytest


def test_topic_crud_and_question_association(client, admin_headers):
    # Create category & subject
    cat_resp = client.post("/api/v1/categories/", json={"name": "Computer Science"}, headers=admin_headers)
    cat_id = cat_resp.json()["id"]

    sub_resp = client.post(
        "/api/v1/subjects/",
        json={"name": "DBMS", "code": "CS-DBMS", "category_id": cat_id},
        headers=admin_headers
    )
    sub_id = sub_resp.json()["id"]

    # 1. Create Topic
    topic_resp = client.post(
        "/api/v1/topics/",
        json={"subject_id": sub_id, "name": "Indexing & B-Trees", "code": "DBMS-IDX"},
        headers=admin_headers
    )
    assert topic_resp.status_code == 201
    topic_id = topic_resp.json()["id"]
    assert topic_resp.json()["name"] == "Indexing & B-Trees"

    # Duplicate topic for same subject should fail
    dup_resp = client.post(
        "/api/v1/topics/",
        json={"subject_id": sub_id, "name": "Indexing & B-Trees"},
        headers=admin_headers
    )
    assert dup_resp.status_code == 400

    # 2. List topics
    list_resp = client.get(f"/api/v1/topics/?subject_id={sub_id}", headers=admin_headers)
    assert list_resp.status_code == 200
    assert list_resp.json()["total"] >= 1

    # 3. Create question linked to topic
    q_resp = client.post(
        "/api/v1/questions/",
        json={
            "subject_id": sub_id,
            "topic_id": topic_id,
            "question_text": "What is the maximum number of keys in a B-tree node of order m?",
            "option_a": "m",
            "option_b": "m - 1",
            "option_c": "m / 2",
            "option_d": "2m",
            "correct_option": "B",
            "marks": 2.0,
            "negative_marks": 0.5,
            "difficulty": "medium"
        },
        headers=admin_headers
    )
    assert q_resp.status_code == 201
    q_data = q_resp.json()
    assert q_data["topic_id"] == topic_id
    assert q_data["topic_name"] == "Indexing & B-Trees"


def test_private_exam_assignment_flow(client, admin_headers, student_headers, student_user):
    cat_resp = client.post("/api/v1/categories/", json={"name": "Private Track"}, headers=admin_headers)
    cat_id = cat_resp.json()["id"]

    sub_resp = client.post(
        "/api/v1/subjects/",
        json={"name": "Special Topics", "code": "ST-101", "category_id": cat_id},
        headers=admin_headers
    )
    sub_id = sub_resp.json()["id"]

    q_resp = client.post(
        "/api/v1/questions/",
        json={
            "subject_id": sub_id,
            "question_text": "Is this a private exam question test statement?",
            "option_a": "Yes",
            "option_b": "No",
            "option_c": "Maybe",
            "option_d": "None",
            "correct_option": "A",
            "marks": 5.0,
            "negative_marks": 0.0,
            "difficulty": "easy"
        },
        headers=admin_headers
    )
    q_id = q_resp.json()["id"]

    now = datetime.now(timezone.utc)
    # Create private examination (is_assigned_only = True)
    exam_payload = {
        "title": "Private Invite-Only Assessment",
        "code": "PRIV-999",
        "category_id": cat_id,
        "subject_id": sub_id,
        "duration_minutes": 30,
        "pass_percentage": 50.0,
        "start_time": (now - timedelta(minutes=5)).isoformat(),
        "end_time": (now + timedelta(hours=2)).isoformat(),
        "is_assigned_only": True,
        "question_ids": [q_id]
    }
    exam_resp = client.post("/api/v1/examinations/", json=exam_payload, headers=admin_headers)
    assert exam_resp.status_code == 201
    exam_id = exam_resp.json()["id"]

    # Publish exam
    client.post(f"/api/v1/examinations/{exam_id}/publish", headers=admin_headers)

    # Student shouldn't see it in available list before being assigned
    avail_resp = client.get("/api/v1/examinations/available", headers=student_headers)
    avail_ids = [e["id"] for e in avail_resp.json()]
    assert exam_id not in avail_ids

    # Attempting to start before assignment should be forbidden
    start_resp = client.post("/api/v1/attempts/start", json={"exam_id": exam_id}, headers=student_headers)
    assert start_resp.status_code == 403

    # Admin assigns student to this examination
    assign_resp = client.post(
        f"/api/v1/examinations/{exam_id}/assign",
        json={"student_ids": [student_user.student_profile.id]},
        headers=admin_headers
    )
    assert assign_resp.status_code == 200

    # Verify assignment list
    list_assign = client.get(f"/api/v1/examinations/{exam_id}/assignments", headers=admin_headers)
    assert list_assign.status_code == 200
    assert len(list_assign.json()) == 1

    # Now student sees it in available exams
    avail_resp_2 = client.get("/api/v1/examinations/available", headers=student_headers)
    avail_ids_2 = [e["id"] for e in avail_resp_2.json()]
    assert exam_id in avail_ids_2

    # And student can successfully start it
    start_resp_2 = client.post("/api/v1/attempts/start", json={"exam_id": exam_id}, headers=student_headers)
    assert start_resp_2.status_code == 200
    assert start_resp_2.json()["remaining_seconds"] > 0


def test_audit_log_generation(client, admin_headers, admin_user):
    # Perform a real login request via API to trigger audit logging
    login_resp = client.post("/api/v1/auth/login", json={
        "username_or_email": admin_user.username,
        "password": "AdminPass123!"
    })
    assert login_resp.status_code == 200

    # Audit log endpoint should return records of admin actions and logins
    audit_resp = client.get("/api/v1/audit-logs/", headers=admin_headers)
    assert audit_resp.status_code == 200
    data = audit_resp.json()
    assert "total" in data
    assert "logs" in data
    assert data["total"] >= 1
    assert any(log["action"] == "LOGIN_SUCCESS" for log in data["logs"])
