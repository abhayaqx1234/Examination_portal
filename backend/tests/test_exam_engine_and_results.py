from datetime import datetime, timezone, timedelta
import pytest


@pytest.fixture
def published_exam(client, admin_headers):
    # Setup Category & Subject
    cat = client.post("/api/v1/categories/", json={"name": "Science"}, headers=admin_headers).json()
    sub = client.post(
        "/api/v1/subjects/",
        json={"name": "Physics", "code": "PHY-101", "category_id": cat["id"]},
        headers=admin_headers
    ).json()

    # Create 2 questions: Q1 (ans=A, marks=2, neg=0.5), Q2 (ans=B, marks=2, neg=0.5)
    q1 = client.post(
        "/api/v1/questions/",
        json={
            "subject_id": sub["id"],
            "question_text": "What is the speed of light in vacuum?",
            "option_a": "3x10^8 m/s",
            "option_b": "3x10^6 m/s",
            "option_c": "3x10^5 m/s",
            "option_d": "Infinity",
            "correct_option": "A",
            "marks": 2.0,
            "negative_marks": 0.5,
            "difficulty": "easy"
        },
        headers=admin_headers
    ).json()

    q2 = client.post(
        "/api/v1/questions/",
        json={
            "subject_id": sub["id"],
            "question_text": "What is the SI unit of Force?",
            "option_a": "Joule",
            "option_b": "Newton",
            "option_c": "Pascal",
            "option_d": "Watt",
            "correct_option": "B",
            "marks": 2.0,
            "negative_marks": 0.5,
            "difficulty": "easy"
        },
        headers=admin_headers
    ).json()

    now = datetime.now(timezone.utc)
    exam = client.post(
        "/api/v1/examinations/",
        json={
            "title": "General Physics Quiz",
            "code": "PHY-QUIZ-1",
            "duration_minutes": 30,
            "pass_percentage": 50.0,
            "start_time": (now - timedelta(minutes=5)).isoformat(),
            "end_time": (now + timedelta(hours=2)).isoformat(),
            "result_release_policy": "immediate",
            "question_ids": [q1["id"], q2["id"]]
        },
        headers=admin_headers
    ).json()

    client.post(f"/api/v1/examinations/{exam['id']}/publish", headers=admin_headers)
    return {"exam": exam, "q1": q1, "q2": q2}


def test_student_available_exams(client, student_headers, published_exam):
    response = client.get("/api/v1/examinations/available", headers=student_headers)
    assert response.status_code == 200
    cards = response.json()
    assert len(cards) >= 1
    assert any(c["id"] == published_exam["exam"]["id"] for c in cards)


def test_exam_attempt_lifecycle_and_evaluation(client, student_headers, published_exam):
    exam_id = published_exam["exam"]["id"]
    q1 = published_exam["q1"]
    q2 = published_exam["q2"]

    # 1. Start Examination Attempt
    start_resp = client.post("/api/v1/attempts/start", json={"exam_id": exam_id}, headers=student_headers)
    assert start_resp.status_code == 200
    attempt_data = start_resp.json()
    attempt_id = attempt_data["attempt_id"]
    assert attempt_data["status"] == "in_progress"
    assert attempt_data["remaining_seconds"] > 0
    assert len(attempt_data["questions"]) == 2

    # Verify sensitive fields are scrubbed
    for q in attempt_data["questions"]:
        assert "correct_option" not in q
        assert "explanation" not in q

    # 2. Answer Question 1: Select Correct Option 'A'
    ans1_resp = client.put(
        f"/api/v1/attempts/{attempt_id}/answer",
        json={"question_id": q1["id"], "selected_option": "A", "is_marked_for_review": False},
        headers=student_headers
    )
    assert ans1_resp.status_code == 200
    assert ans1_resp.json()["selected_option"] == "A"

    # 3. Answer Question 2: Select Incorrect Option 'C' (Correct was 'B')
    ans2_resp = client.put(
        f"/api/v1/attempts/{attempt_id}/answer",
        json={"question_id": q2["id"], "selected_option": "C", "is_marked_for_review": True},
        headers=student_headers
    )
    assert ans2_resp.status_code == 200
    assert ans2_resp.json()["is_marked_for_review"] is True

    # 4. Check Attempt Status Endpoint
    status_resp = client.get(f"/api/v1/attempts/{attempt_id}/status", headers=student_headers)
    assert status_resp.status_code == 200
    assert status_resp.json()["status"] == "in_progress"

    # 5. Submit Examination
    submit_resp = client.post(f"/api/v1/attempts/{attempt_id}/submit", headers=student_headers)
    assert submit_resp.status_code == 200
    submit_data = submit_resp.json()
    assert submit_data["status"] == "submitted"
    assert submit_data["result_available"] is True
    result_id = submit_data["result_id"]

    # 6. Retrieve Evaluated Result
    result_resp = client.get(f"/api/v1/results/{result_id}", headers=student_headers)
    assert result_resp.status_code == 200
    res = result_resp.json()
    assert res["total_questions"] == 2
    assert res["attempted_questions"] == 2
    assert res["correct_answers"] == 1
    assert res["incorrect_answers"] == 1
    assert res["unattempted_questions"] == 0
    # Expected marks: Q1 correct (+2.0), Q2 incorrect (-0.5) => Obtained = 1.5 out of 4.0
    assert res["obtained_marks"] == 1.5
    assert res["total_marks"] == 4.0
    # Percentage: 1.5 / 4.0 = 37.5% -> Pass is 50.0% => is_passed is False
    assert res["percentage"] == 37.5
    assert res["is_passed"] is False

    # 7. Repeated submission is idempotent
    repeat_submit = client.post(f"/api/v1/attempts/{attempt_id}/submit", headers=student_headers)
    assert repeat_submit.status_code == 200
    assert repeat_submit.json()["status"] == "submitted"

    # 8. Cannot answer after submission
    late_ans = client.put(
        f"/api/v1/attempts/{attempt_id}/answer",
        json={"question_id": q1["id"], "selected_option": "B"},
        headers=student_headers
    )
    assert late_ans.status_code == 400
