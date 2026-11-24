from datetime import datetime, timezone, timedelta
import pytest


@pytest.fixture
def test_setup_for_exam(client, admin_headers):
    cat_resp = client.post("/api/v1/categories/", json={"name": "Engineering"}, headers=admin_headers)
    cat_id = cat_resp.json()["id"]

    sub_resp = client.post(
        "/api/v1/subjects/",
        json={"name": "Operating Systems", "code": "OS-201", "category_id": cat_id},
        headers=admin_headers
    )
    sub_id = sub_resp.json()["id"]

    q1_resp = client.post(
        "/api/v1/questions/",
        json={
            "subject_id": sub_id,
            "question_text": "Which scheduler selects processes from ready queue to CPU?",
            "option_a": "Short-term scheduler",
            "option_b": "Long-term scheduler",
            "option_c": "Medium-term scheduler",
            "option_d": "Dispatcher",
            "correct_option": "A",
            "marks": 2.0,
            "negative_marks": 0.5,
            "difficulty": "easy"
        },
        headers=admin_headers
    )
    q1_id = q1_resp.json()["id"]

    q2_resp = client.post(
        "/api/v1/questions/",
        json={
            "subject_id": sub_id,
            "question_text": "Which condition is NOT required for deadlock?",
            "option_a": "Mutual Exclusion",
            "option_b": "Hold and Wait",
            "option_c": "Preemption",
            "option_d": "Circular Wait",
            "correct_option": "C",
            "marks": 2.0,
            "negative_marks": 0.5,
            "difficulty": "medium"
        },
        headers=admin_headers
    )
    q2_id = q2_resp.json()["id"]

    return {"cat_id": cat_id, "sub_id": sub_id, "q_ids": [q1_id, q2_id]}


def test_create_examination(client, admin_headers, test_setup_for_exam):
    now = datetime.now(timezone.utc)
    start_time = now - timedelta(hours=1)
    end_time = now + timedelta(hours=5)

    payload = {
        "title": "Operating Systems Midterm",
        "code": "OS-MID-2026",
        "description": "Standard Midterm Examination",
        "category_id": test_setup_for_exam["cat_id"],
        "subject_id": test_setup_for_exam["sub_id"],
        "duration_minutes": 60,
        "pass_percentage": 40.0,
        "start_time": start_time.isoformat(),
        "end_time": end_time.isoformat(),
        "shuffle_questions": False,
        "result_release_policy": "immediate",
        "question_ids": test_setup_for_exam["q_ids"]
    }

    response = client.post("/api/v1/examinations/", json=payload, headers=admin_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["code"] == "OS-MID-2026"
    assert data["total_marks"] == 4.0
    assert data["question_count"] == 2
    assert data["is_published"] is False


def test_invalid_exam_times_rejected(client, admin_headers, test_setup_for_exam):
    now = datetime.now(timezone.utc)
    # end_time before start_time
    payload = {
        "title": "Invalid Timing Exam",
        "code": "INV-001",
        "duration_minutes": 30,
        "start_time": (now + timedelta(hours=2)).isoformat(),
        "end_time": (now + timedelta(hours=1)).isoformat()
    }
    response = client.post("/api/v1/examinations/", json=payload, headers=admin_headers)
    assert response.status_code == 422


def test_publish_examination(client, admin_headers, test_setup_for_exam):
    now = datetime.now(timezone.utc)
    create_resp = client.post(
        "/api/v1/examinations/",
        json={
            "title": "Publish Test Exam",
            "code": "PUB-001",
            "duration_minutes": 45,
            "start_time": (now - timedelta(minutes=10)).isoformat(),
            "end_time": (now + timedelta(hours=2)).isoformat(),
            "question_ids": test_setup_for_exam["q_ids"]
        },
        headers=admin_headers
    )
    exam_id = create_resp.json()["id"]

    pub_resp = client.post(f"/api/v1/examinations/{exam_id}/publish", headers=admin_headers)
    assert pub_resp.status_code == 200
    assert pub_resp.json()["is_published"] is True
