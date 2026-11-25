# 06 — END-TO-END AUTOMATED VERIFICATION REPORT

**Test File:** `backend/tests/test_e2e_flow.py`  
**Execution Environment:** Python 3.11, Pytest 9.2, FastAPI TestClient  
**Total Steps:** 14  
**Status:** **100% PASSED** (0 Failures, 0 Errors)

---

## 1. Executive Summary

This automated test executes the complete, uninterrupted lifecycle of the Online Examination Portal as specified in the project guidelines. Every critical boundary—including role-based access control, question sanitization, private exam enrollment, timer synchronization, answer persistence, and mathematical grading accuracy—is verified programmatically through live HTTP API requests.

```
======================== 1 passed in 1.13s =========================
Full Test Suite: 22 passed, 1 warning in 8.52s (69% Code Coverage)
```

---

## 2. Step-by-Step Execution Log

### Step 1: Administrator Authentication
- **Action:** `POST /api/v1/auth/login` with administrator credentials.
- **Verification:** HTTP 200 OK received; JWT bearer token issued; decoded payload verifies `role: "admin"`.
- **Result:** `PASS` — Admin successfully authenticated with valid JWT.

### Step 2: Category Creation
- **Action:** `POST /api/v1/categories/` with payload `{"name": "E2E National Certification", "description": "Standardized CS Certification Track"}`.
- **Verification:** HTTP 201 Created; database generated entity ID; response confirms persistence.
- **Result:** `PASS` — Category created successfully (ID: 1).

### Step 3: Subject Creation
- **Action:** `POST /api/v1/subjects/` linked to Category ID 1 (`{"name": "Distributed Systems", "code": "CS-DIST-501"}`).
- **Verification:** HTTP 201 Created; foreign key `category_id` verified; unique code indexed.
- **Result:** `PASS` — Subject created successfully (ID: 1).

### Step 4: Topic Creation
- **Action:** `POST /api/v1/topics/` linked to Subject ID 1 (`{"name": "Consensus & Raft Algorithm", "code": "DIST-TOP-01"}`).
- **Verification:** HTTP 201 Created; topic associated under Subject hierarchy.
- **Result:** `PASS` — Topic created successfully (ID: 1).

### Step 5: Question Bank Population (3 MCQs)
- **Action:** `POST /api/v1/questions/` for 3 distinct distributed systems questions with marks, negative marking, and explanations.
  - Q1: Leader role in Raft (`+4.0` marks, `-1.0` negative, Correct: `A`)
  - Q2: CAP theorem Availability (`+3.0` marks, `-1.0` negative, Correct: `B`)
  - Q3: Raft election timeout (`+3.0` marks, `-0.5` negative, Correct: `A`)
- **Verification:** All 3 questions returned HTTP 201 Created; total question bank marks = `10.0`.
- **Result:** `PASS` — Created 3 MCQs in Question Bank (IDs: [1, 2, 3]).

### Step 6: Student Account Creation (Admin)
- **Action:** `POST /api/v1/students/` creating candidate `Maya Lin` (Roll No: `STUD-E2E-2026`).
- **Verification:** HTTP 201 Created; password hashed using bcrypt; response strips plaintext password.
- **Result:** `PASS` — Student created (Profile ID: 1, User ID: 2).

### Step 7: Student Authentication & Role-Based Access Control (RBAC)
- **Action:** `POST /api/v1/auth/login` with candidate credentials, followed by unauthorized attempt to call `GET /api/v1/students/`.
- **Verification:** Login returns HTTP 200 with JWT bearing `role: "student"`. Calling admin route returns HTTP 403 Forbidden.
- **Result:** `PASS` — Student authenticated; RBAC prevents unauthorized access to administrative APIs.

### Step 8: Examination Creation (Private / Assigned-only)
- **Action:** `POST /api/v1/examinations/` with `is_assigned_only = True`, duration 45 mins, pass criteria 50.0%, linking the 3 questions. Followed by `POST /api/v1/examinations/{id}/publish`.
- **Verification:** HTTP 201 Created; exam published; total marks automatically calculated to `10.0`.
- **Result:** `PASS` — Examination created and published (ID: 1, Code: E2E-FINAL-001).

### Step 9: Access Restriction Validation (Student blocked before enrollment)
- **Action:** Candidate queries `GET /api/v1/examinations/available` and calls `POST /api/v1/attempts/start`.
- **Verification:** Exam is absent from student's available list; direct attempt returns HTTP 403 Forbidden.
- **Result:** `PASS` — Unassigned students cannot view or start private examinations.

### Step 10: Student Exam Enrollment
- **Action:** Admin calls `POST /api/v1/examinations/{id}/assign` with `{"student_ids": [1]}`.
- **Verification:** HTTP 200 OK; calling `GET /examinations/{id}/assignments` confirms candidate enrollment.
- **Result:** `PASS` — Student successfully assigned to exam #1.

### Step 11: Attempt Start & Question Sanitization (Zero Answer Leakage)
- **Action:** Enrolled candidate calls `POST /api/v1/attempts/start`.
- **Verification:** HTTP 200 OK; attempt record created; server deadline computed. Every delivered question was checked via assert statements: neither `correct_option` nor `explanation` were present in the payload.
- **Result:** `PASS` — Attempt started; questions delivered with complete answer sanitization.

### Step 12: Answer Persistence & Review State
- **Action:** Candidate answers Q1 as "A" (Correct), Q2 as "A" (Incorrect), and leaves Q3 unattempted with `is_marked_for_review = True`. Client then simulates a browser refresh by calling `POST /api/v1/attempts/start`.
- **Verification:** Resumed attempt payload preserves all previously recorded selections and review flags.
- **Result:** `PASS` — Saved answers persist across requests and page reloads.

### Step 13: Exam Submission & Grading
- **Action:** Candidate calls `POST /api/v1/attempts/{id}/submit`. Followed immediately by a duplicate submission request.
- **Verification:** Status transitions to `submitted`; evaluation triggers automatically; duplicate submission is handled gracefully and idempotently.
- **Result:** `PASS` — Exam submitted and graded; duplicate submissions safely blocked.

### Step 14: Result Verification & Mathematical Precision
- **Action:** Candidate calls `GET /api/v1/results/{result_id}`, Admin calls `GET /api/v1/results/exam/{id}/summary`, and Admin attempts `DELETE /api/v1/questions/{q_id}`.
- **Verification:**
  - `total_questions = 3`, `attempted_questions = 2`, `unattempted_questions = 1`
  - `correct_answers = 1` (Q1: `+4.0` marks)
  - `incorrect_answers = 1` (Q2: `-1.0` penalty)
  - `obtained_marks = 3.0` out of `10.0`
  - `percentage = 30.0%`
  - Pass criterion was `50.0%` -> `is_passed = False` (FAILED)
  - Full `question_breakdown` with solutions and explanations is now released.
  - Exam summary confirms 1 completed attempt with average score of 3.0.
  - Deleting the attempted question is rejected with HTTP 400 Bad Request.
- **Result:** `PASS` — Mathematical grading, result release, and question deletion protections confirmed to 100% precision.
