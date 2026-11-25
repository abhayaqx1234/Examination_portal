from datetime import datetime, timezone, timedelta
import pytest
from fastapi.testclient import TestClient


def test_complete_14_step_e2e_portal_flow(client: TestClient, admin_user):
    """
    Comprehensive End-to-End Test executing the complete 14-step portal lifecycle:
    1. Admin Login
    2. Category Creation
    3. Subject Creation
    4. Topic Creation
    5. Question Bank Population (3 MCQs with marks, negative marking, explanations)
    6. Student Creation (Admin)
    7. Student Login & Auth Verification
    8. Examination Creation (Private / Assigned-only)
    9. Access Restriction Validation (Student blocked before enrollment)
    10. Student Exam Enrollment
    11. Attempt Start & Question Sanitization (no leaked answers)
    12. Answer Persistence & Mark for Review
    13. Exam Submission & Real-Time Grading
    14. Result Verification & Score Accuracy Checks
    """

    # -------------------------------------------------------------------------
    # STEP 1: Initialize / Login as Administrator
    # -------------------------------------------------------------------------
    admin_login_resp = client.post("/api/v1/auth/login", json={
        "username_or_email": admin_user.username,
        "password": "AdminPass123!"
    })
    assert admin_login_resp.status_code == 200, f"Step 1 Failed: {admin_login_resp.text}"
    admin_token = admin_login_resp.json()["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    assert admin_login_resp.json()["role"] == "admin"
    print("✅ Step 1: Admin successfully authenticated with valid JWT.")

    # -------------------------------------------------------------------------
    # STEP 2: Create Category
    # -------------------------------------------------------------------------
    cat_payload = {
        "name": "E2E National Certification",
        "description": "Standardized Computer Science Certification Track"
    }
    cat_resp = client.post("/api/v1/categories/", json=cat_payload, headers=admin_headers)
    assert cat_resp.status_code == 201, f"Step 2 Failed: {cat_resp.text}"
    cat_data = cat_resp.json()
    cat_id = cat_data["id"]
    assert cat_data["name"] == cat_payload["name"]
    print(f"✅ Step 2: Category created successfully (ID: {cat_id}).")

    # -------------------------------------------------------------------------
    # STEP 3: Create Subject linked to Category
    # -------------------------------------------------------------------------
    sub_payload = {
        "name": "Distributed Systems",
        "code": "CS-DIST-501",
        "category_id": cat_id,
        "description": "Consensus, Fault Tolerance, Raft, Paxos"
    }
    sub_resp = client.post("/api/v1/subjects/", json=sub_payload, headers=admin_headers)
    assert sub_resp.status_code == 201, f"Step 3 Failed: {sub_resp.text}"
    sub_data = sub_resp.json()
    sub_id = sub_data["id"]
    assert sub_data["code"] == "CS-DIST-501"
    print(f"✅ Step 3: Subject created successfully (ID: {sub_id}).")

    # -------------------------------------------------------------------------
    # STEP 4: Create Topic linked to Subject
    # -------------------------------------------------------------------------
    top_payload = {
        "subject_id": sub_id,
        "name": "Consensus & Raft Algorithm",
        "code": "DIST-TOP-01",
        "description": "Leader Election, Log Replication, Safety"
    }
    top_resp = client.post("/api/v1/topics/", json=top_payload, headers=admin_headers)
    assert top_resp.status_code == 201, f"Step 4 Failed: {top_resp.text}"
    top_data = top_resp.json()
    top_id = top_data["id"]
    assert top_data["name"] == top_payload["name"]
    print(f"✅ Step 4: Topic created successfully (ID: {top_id}).")

    # -------------------------------------------------------------------------
    # STEP 5: Create 3 Questions linked to Subject & Topic
    # -------------------------------------------------------------------------
    questions_to_create = [
        {
            "subject_id": sub_id,
            "topic_id": top_id,
            "category_id": cat_id,
            "question_text": "What is the primary role of the Leader node in the Raft consensus protocol?",
            "option_a": "Accept client requests and manage log replication",
            "option_b": "Forward all writes to the candidate cluster",
            "option_c": "Elect follower nodes every heartbeat interval",
            "option_d": "Hash block headers for consensus proof",
            "correct_option": "A",
            "marks": 4.0,
            "negative_marks": 1.0,
            "difficulty": "medium",
            "explanation": "In Raft, the elected leader manages log replication to all follower nodes."
        },
        {
            "subject_id": sub_id,
            "topic_id": top_id,
            "category_id": cat_id,
            "question_text": "In the CAP theorem, which property guarantees that every non-failing node returns a response?",
            "option_a": "Consistency",
            "option_b": "Availability",
            "option_c": "Partition Tolerance",
            "option_d": "Atomicity",
            "correct_option": "B",
            "marks": 3.0,
            "negative_marks": 1.0,
            "difficulty": "easy",
            "explanation": "Availability guarantees that every request receives a non-error response without guarantee of most recent write."
        },
        {
            "subject_id": sub_id,
            "topic_id": top_id,
            "category_id": cat_id,
            "question_text": "What happens in Raft when election timeout elapses without receiving heartbeats from a valid leader?",
            "option_a": "Follower transitions to Candidate state and increments term",
            "option_b": "Node immediately shuts down to prevent split brain",
            "option_c": "Leader steps down to spectator",
            "option_d": "Log entries are cleared from memory",
            "correct_option": "A",
            "marks": 3.0,
            "negative_marks": 0.5,
            "difficulty": "medium",
            "explanation": "A follower times out, increments its current term, converts to candidate, and starts a new election."
        }
    ]

    created_q_ids = []
    for q_idx, q_item in enumerate(questions_to_create, 1):
        q_resp = client.post("/api/v1/questions/", json=q_item, headers=admin_headers)
        assert q_resp.status_code == 201, f"Step 5 Q{q_idx} Failed: {q_resp.text}"
        q_created = q_resp.json()
        assert q_created["topic_id"] == top_id
        assert q_created["marks"] == q_item["marks"]
        created_q_ids.append(q_created["id"])

    assert len(created_q_ids) == 3
    print(f"✅ Step 5: Created 3 MCQs in Question Bank (IDs: {created_q_ids}).")

    # -------------------------------------------------------------------------
    # STEP 6: Create Student account via admin endpoint
    # -------------------------------------------------------------------------
    student_payload = {
        "username": "e2e_student_candidate",
        "email": "candidate.e2e@university.edu",
        "password": "CandidatePass123!",
        "full_name": "Maya Lin",
        "student_id": "STUD-E2E-2026",
        "department": "Computer Science & Engineering",
        "phone": "9123456780"
    }
    st_create_resp = client.post("/api/v1/students/", json=student_payload, headers=admin_headers)
    assert st_create_resp.status_code == 201, f"Step 6 Failed: {st_create_resp.text}"
    student_data = st_create_resp.json()
    student_profile_id = student_data["id"]
    assert "password" not in student_data
    assert student_data["username"] == student_payload["username"]
    print(f"✅ Step 6: Student '{student_payload['full_name']}' created (Profile ID: {student_profile_id}).")

    # -------------------------------------------------------------------------
    # STEP 7: Student Login & Token Verification
    # -------------------------------------------------------------------------
    st_login_resp = client.post("/api/v1/auth/login", json={
        "username_or_email": student_payload["username"],
        "password": student_payload["password"]
    })
    assert st_login_resp.status_code == 200, f"Step 7 Failed: {st_login_resp.text}"
    st_auth_data = st_login_resp.json()
    student_token = st_auth_data["access_token"]
    student_headers = {"Authorization": f"Bearer {student_token}"}
    assert st_auth_data["role"] == "student"
    assert st_auth_data["student_id"] == "STUD-E2E-2026"

    # Verify student cannot access admin-only endpoints (RBAC validation)
    rbac_check = client.get("/api/v1/students/", headers=student_headers)
    assert rbac_check.status_code == 403, "RBAC check failed: Student accessed admin endpoint!"
    print("✅ Step 7: Student logged in; JWT issued with role='student'; RBAC security check passed.")

    # -------------------------------------------------------------------------
    # STEP 8: Create Examination (Admin) with Private Enrollment Required
    # -------------------------------------------------------------------------
    now = datetime.now(timezone.utc)
    exam_payload = {
        "title": "E2E Final Comprehensive Exam 2026",
        "code": "E2E-FINAL-001",
        "description": "Standardized private proctored examination.",
        "category_id": cat_id,
        "subject_id": sub_id,
        "duration_minutes": 45,
        "pass_percentage": 50.0,
        "start_time": (now - timedelta(minutes=10)).isoformat(),
        "end_time": (now + timedelta(hours=3)).isoformat(),
        "is_assigned_only": True,
        "shuffle_questions": False,
        "result_release_policy": "immediate",
        "question_ids": created_q_ids
    }
    exam_create_resp = client.post("/api/v1/examinations/", json=exam_payload, headers=admin_headers)
    assert exam_create_resp.status_code == 201, f"Step 8 Failed: {exam_create_resp.text}"
    exam_id = exam_create_resp.json()["id"]

    # Publish the exam
    pub_resp = client.post(f"/api/v1/examinations/{exam_id}/publish", headers=admin_headers)
    assert pub_resp.status_code == 200
    print(f"✅ Step 8: Examination created and published (ID: {exam_id}, Code: E2E-FINAL-001).")

    # -------------------------------------------------------------------------
    # STEP 9: Access Restriction Validation (Student blocked before enrollment)
    # -------------------------------------------------------------------------
    # Check student available exams list: should NOT be listed
    avail_before = client.get("/api/v1/examinations/available", headers=student_headers)
    assert avail_before.status_code == 200
    assert exam_id not in [e["id"] for e in avail_before.json()]

    # Directly trying to start attempt must return 403 Forbidden
    start_unassigned = client.post("/api/v1/attempts/start", json={"exam_id": exam_id}, headers=student_headers)
    assert start_unassigned.status_code == 403, "Security violation: Unassigned student started private exam!"
    print("✅ Step 9: Private exam is hidden from unassigned student; unauthorized start returns 403.")

    # -------------------------------------------------------------------------
    # STEP 10: Admin assigns Student to Examination
    # -------------------------------------------------------------------------
    assign_resp = client.post(
        f"/api/v1/examinations/{exam_id}/assign",
        json={"student_ids": [student_profile_id]},
        headers=admin_headers
    )
    assert assign_resp.status_code == 200

    # Verify assignment list
    assignments = client.get(f"/api/v1/examinations/{exam_id}/assignments", headers=admin_headers)
    assert assignments.status_code == 200
    assert any(a["student_id"] == student_profile_id for a in assignments.json())
    print(f"✅ Step 10: Student successfully assigned to exam #{exam_id}.")

    # -------------------------------------------------------------------------
    # STEP 11: Attempt Start & Question Sanitization (no leaked answers)
    # -------------------------------------------------------------------------
    # Now student sees the exam
    avail_after = client.get("/api/v1/examinations/available", headers=student_headers)
    assert exam_id in [e["id"] for e in avail_after.json()]

    # Student starts attempt
    start_resp = client.post("/api/v1/attempts/start", json={"exam_id": exam_id}, headers=student_headers)
    assert start_resp.status_code == 200, f"Step 11 Failed: {start_resp.text}"
    attempt_data = start_resp.json()
    attempt_id = attempt_data["attempt_id"]
    assert attempt_data["remaining_seconds"] > 0
    assert len(attempt_data["questions"]) == 3

    # CRITICAL LEAKAGE TEST: verify correct_option and explanation are stripped
    for delivered_q in attempt_data["questions"]:
        assert "correct_option" not in delivered_q, "SECURITY LEAK: correct_option was exposed to candidate!"
        assert "explanation" not in delivered_q, "SECURITY LEAK: explanation was exposed to candidate!"
        assert delivered_q["option_a"] is not None
        assert delivered_q["marks"] > 0
    print(f"✅ Step 11: Attempt #{attempt_id} started. Server timer synchronized. Correct answers strictly sanitized.")

    # -------------------------------------------------------------------------
    # STEP 12: Answer Persistence & Mark for Review
    # -------------------------------------------------------------------------
    # Candidate answers:
    # Q1 (created_q_ids[0]): Answer "A" (CORRECT, +4.0 marks)
    ans1_resp = client.put(
        f"/api/v1/attempts/{attempt_id}/answer",
        json={"question_id": created_q_ids[0], "selected_option": "A", "is_marked_for_review": False},
        headers=student_headers
    )
    assert ans1_resp.status_code == 200
    assert ans1_resp.json()["selected_option"] == "A"

    # Q2 (created_q_ids[1]): Answer "A" (INCORRECT, -1.0 penalty, correct is B)
    ans2_resp = client.put(
        f"/api/v1/attempts/{attempt_id}/answer",
        json={"question_id": created_q_ids[1], "selected_option": "A", "is_marked_for_review": False},
        headers=student_headers
    )
    assert ans2_resp.status_code == 200
    assert ans2_resp.json()["selected_option"] == "A"

    # Q3 (created_q_ids[2]): Leave UNATTEMPTED, but mark for review
    ans3_resp = client.put(
        f"/api/v1/attempts/{attempt_id}/answer",
        json={"question_id": created_q_ids[2], "selected_option": None, "is_marked_for_review": True},
        headers=student_headers
    )
    assert ans3_resp.status_code == 200
    assert ans3_resp.json()["is_marked_for_review"] is True

    # Test Idempotency: Re-start/resume attempt should retain saved answers
    resume_resp = client.post("/api/v1/attempts/start", json={"exam_id": exam_id}, headers=student_headers)
    assert resume_resp.status_code == 200
    resumed_answers = resume_resp.json()["saved_answers"]
    assert resumed_answers[str(created_q_ids[0])]["selected_option"] == "A"
    assert resumed_answers[str(created_q_ids[1])]["selected_option"] == "A"
    assert resumed_answers[str(created_q_ids[2])]["is_marked_for_review"] is True
    print("✅ Step 12: Answers persisted in DB across API calls and page refreshes; review state maintained.")

    # -------------------------------------------------------------------------
    # STEP 13: Exam Submission & Real-Time Grading
    # -------------------------------------------------------------------------
    submit_resp = client.post(f"/api/v1/attempts/{attempt_id}/submit", json={"is_timeout": False}, headers=student_headers)
    assert submit_resp.status_code == 200, f"Step 13 Failed: {submit_resp.text}"
    submit_data = submit_resp.json()
    assert submit_data["status"] == "submitted"
    assert submit_data["result_available"] is True
    result_id = submit_data["result_id"]
    assert result_id is not None

    # Duplicate submission prevention
    dup_submit = client.post(f"/api/v1/attempts/{attempt_id}/submit", json={"is_timeout": False}, headers=student_headers)
    assert dup_submit.status_code == 200
    assert "previously submitted" in dup_submit.json()["message"]
    print(f"✅ Step 13: Examination submitted and graded automatically (Result ID: {result_id}). Duplicate submission safely handled.")

    # -------------------------------------------------------------------------
    # STEP 14: Result Verification & Score Accuracy Checks
    # -------------------------------------------------------------------------
    # Expected Mathematics:
    # Total marks = 4.0 + 3.0 + 3.0 = 10.0
    # Q1: Correct -> +4.0
    # Q2: Incorrect -> -1.0 penalty
    # Q3: Unattempted -> 0.0
    # Net Score = 4.0 - 1.0 = 3.0 out of 10.0 (30.0%)
    # Pass criteria was 50.0% -> Candidate status should be FAILED (is_passed = False)
    
    # 1. Student views own result
    res_resp = client.get(f"/api/v1/results/{result_id}", headers=student_headers)
    assert res_resp.status_code == 200, f"Step 14 Result fetch failed: {res_resp.text}"
    res_data = res_resp.json()

    assert res_data["total_questions"] == 3
    assert res_data["attempted_questions"] == 2
    assert res_data["correct_answers"] == 1
    assert res_data["incorrect_answers"] == 1
    assert res_data["unattempted_questions"] == 1
    assert res_data["total_marks"] == 10.0
    assert res_data["obtained_marks"] == 3.0
    assert res_data["percentage"] == 30.0
    assert res_data["is_passed"] is False

    # 2. Results detail breakdown should now include solutions after submission
    assert "question_breakdown" in res_data
    assert len(res_data["question_breakdown"]) == 3
    # Check that correct answers and explanations are present in results
    q1_result = next(q for q in res_data["question_breakdown"] if q["question_id"] == created_q_ids[0])
    assert q1_result["selected_option"] == "A"
    assert q1_result["correct_option"] == "A"
    assert q1_result["is_correct"] is True
    assert q1_result["marks_awarded"] == 4.0
    assert q1_result["explanation"] is not None

    q2_result = next(q for q in res_data["question_breakdown"] if q["question_id"] == created_q_ids[1])
    assert q2_result["selected_option"] == "A"
    assert q2_result["correct_option"] == "B"
    assert q2_result["is_correct"] is False
    assert q2_result["marks_awarded"] == -1.0

    # 3. Admin views exam-level analytics
    exam_results_resp = client.get(f"/api/v1/results/exam/{exam_id}/summary", headers=admin_headers)
    assert exam_results_resp.status_code == 200
    exam_stats = exam_results_resp.json()
    assert exam_stats["total_attempts"] >= 1
    assert "average_score" in exam_stats

    # 4. Verify Question Edit Protection: Attempting to delete or alter a question used in this completed attempt must fail
    del_q_attempt = client.delete(f"/api/v1/questions/{created_q_ids[0]}", headers=admin_headers)
    assert del_q_attempt.status_code == 400, "Integrity failure: Question used in completed attempt was deleted!"

    print("✅ Step 14: Automated grading verified to exact mathematical precision (Score: 3.0/10.0, 30.0%, Passed: False).")
    print("🎉 ALL 14 E2E LIFECYCLE STEPS PASSED WITH 100% SUCCESS!")
