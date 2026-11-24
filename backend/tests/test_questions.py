import pytest


@pytest.fixture
def test_category(client, admin_headers):
    resp = client.post(
        "/api/v1/categories/",
        json={"name": "Computer Science", "description": "CS Core"},
        headers=admin_headers
    )
    return resp.json()


@pytest.fixture
def test_subject(client, admin_headers, test_category):
    resp = client.post(
        "/api/v1/subjects/",
        json={
            "name": "Database Management Systems",
            "code": "CS-301",
            "description": "RDBMS & SQL",
            "category_id": test_category["id"]
        },
        headers=admin_headers
    )
    return resp.json()


def test_create_and_get_question(client, admin_headers, test_subject):
    payload = {
        "subject_id": test_subject["id"],
        "question_text": "What does SQL stand for?",
        "option_a": "Structured Query Language",
        "option_b": "Simple Question Language",
        "option_c": "Standard Query Logic",
        "option_d": "Sequential Query List",
        "correct_option": "A",
        "explanation": "SQL stands for Structured Query Language.",
        "marks": 2.0,
        "negative_marks": 0.5,
        "difficulty": "easy"
    }
    response = client.post("/api/v1/questions/", json=payload, headers=admin_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["question_text"] == "What does SQL stand for?"
    assert data["correct_option"] == "A"
    assert data["marks"] == 2.0
    assert data["negative_marks"] == 0.5


def test_filter_questions(client, admin_headers, test_subject):
    # Create question
    client.post(
        "/api/v1/questions/",
        json={
            "subject_id": test_subject["id"],
            "question_text": "Which ACID property ensures all or nothing execution?",
            "option_a": "Atomicity",
            "option_b": "Consistency",
            "option_c": "Isolation",
            "option_d": "Durability",
            "correct_option": "A",
            "marks": 1.0,
            "negative_marks": 0.25,
            "difficulty": "medium"
        },
        headers=admin_headers
    )

    response = client.get(f"/api/v1/questions/?subject_id={test_subject['id']}&difficulty=medium", headers=admin_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1
    assert any("ACID" in q["question_text"] for q in data["questions"])
