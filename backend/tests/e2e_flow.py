import sys
import os

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

print("\n--- Starting End-to-End Application Verification ---")

# 1. Admin Login
res = client.post("/api/v1/auth/login", json={"username_or_email": "admin", "password": "Admin@12345"})
assert res.status_code == 200, f"Admin login failed: {res.text}"
admin_token = res.json()["access_token"]
print("  [PASS] 1. Admin Login: OK (Bearer JWT issued)")

# 2. Admin Dashboard Stats
res = client.get("/api/v1/results/admin/dashboard-stats", headers={"Authorization": f"Bearer {admin_token}"})
assert res.status_code == 200
print(f"  [PASS] 2. Admin Dashboard Stats: OK (Total Students: {res.json()['total_students']})")

# 3. Student Login
res = client.post("/api/v1/auth/login", json={"username_or_email": "student1", "password": "Student@123"})
assert res.status_code == 200, f"Student login failed: {res.text}"
student_token = res.json()["access_token"]
print("  [PASS] 3. Student Login: OK")

# 4. Student Available Exams
res = client.get("/api/v1/examinations/available", headers={"Authorization": f"Bearer {student_token}"})
assert res.status_code == 200
available_exams = res.json()
print(f"  [PASS] 4. Available Exams Catalog: OK ({len(available_exams)} active exams)")
exam_to_attempt = available_exams[0]

# 5. Start Exam
res = client.post("/api/v1/attempts/start", json={"exam_id": exam_to_attempt["id"]}, headers={"Authorization": f"Bearer {student_token}"})
assert res.status_code == 200
attempt_data = res.json()
attempt_id = attempt_data["attempt_id"]
print(f"  [PASS] 5. Exam Session Started: OK (Attempt #{attempt_id}, Remaining: {attempt_data['remaining_seconds']}s)")

# 6. Save Answers
for q in attempt_data["questions"]:
    res = client.put(
        f"/api/v1/attempts/{attempt_id}/answer",
        json={"question_id": q["id"], "selected_option": "A", "is_marked_for_review": False},
        headers={"Authorization": f"Bearer {student_token}"}
    )
    assert res.status_code == 200
print("  [PASS] 6. Autosaved Answers to Database: OK")

# 7. Submit Exam
res = client.post(f"/api/v1/attempts/{attempt_id}/submit", headers={"Authorization": f"Bearer {student_token}"})
assert res.status_code == 200
sub_data = res.json()
result_id = sub_data["result_id"]
print(f"  [PASS] 7. Exam Submitted & Graded: OK (Status: {sub_data['status']}, Result #{result_id})")

# 8. View Result
res = client.get(f"/api/v1/results/{result_id}", headers={"Authorization": f"Bearer {student_token}"})
assert res.status_code == 200
res_data = res.json()
print(f"  [PASS] 8. Result Scorecard: OK (Score: {res_data['obtained_marks']}/{res_data['total_marks']}, Status: {res_data['status']})")

# 9. Admin checks exam summary
res = client.get(f"/api/v1/results/exam/{exam_to_attempt['id']}/summary", headers={"Authorization": f"Bearer {admin_token}"})
assert res.status_code == 200
summary = res.json()
print(f"  [PASS] 9. Admin Analytics Updated: OK (Total Attempts: {summary['total_attempts']}, Average: {summary['average_score']})")

print("\n🎉 COMPLETE APPLICATION FLOW PASSED WITH 100% SUCCESS!\n")
