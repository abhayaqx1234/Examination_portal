# 01. README Claims Verification Report

This report documents the rigorous verification of all claims made in the project `README.md`, verified against real code execution, database queries, and automated tests.

**Audit Date:** November 25, 2026  
**Auditor:** Senior Full-Stack Engineer / System Auditor  
**Environment:** Python 3.11.9, Windows 11, SQLite 3 (local fallback) / PostgreSQL driver (production ready)

---

## Verification Matrix

| # | Claim in README | Verification Method | Result | Notes & Real Output Evidence |
|---|-----------------|---------------------|--------|------------------------------|
| **1** | Setup works with given commands | Executed `pip install -r backend/requirements.txt`, `pip install -r frontend/requirements.txt`, `python -m alembic upgrade head` | ✅ **Verified** | All dependencies installed cleanly; Alembic migration applied successfully. |
| **2** | 10 database entities exist | Inspected `engine` tables via SQLAlchemy Inspector and queried table names in `minor.db` | ✅ **Verified** | Found tables: `users`, `students`, `categories`, `subjects`, `questions`, `examinations`, `examination_questions`, `examination_attempts`, `student_answers`, `results` (plus `alembic_version`). |
| **3** | SQLite fallback works when `DATABASE_URL` is unset | Unset `DATABASE_URL`, ran `app.database.initialize_database()` | ✅ **Verified** | Engine cleanly initializes `sqlite:///.../backend/minor.db` with `pool_pre_ping=True`. `GET /health` returns `status: ok`, `dialect: sqlite`. |
| **4** | Alembic migrations are complete & reversible | Executed `alembic downgrade base` followed by `alembic upgrade head` | ✅ **Verified** | Schema successfully tore down to empty base and rebuilt cleanly to revision `af2d20309f55`. |
| **5** | Seeders create admin, students, subjects, questions, exams | Ran `seed_admin` and `seed_demo_data` consecutively twice to verify idempotency | ✅ **Verified** | Initial run creates records; second run detects existing records and exits without creating duplicate entries or throwing integrity errors. |
| **6** | Demo credentials work | Authenticated against `/api/v1/auth/login` using all 3 seeded accounts | ✅ **Verified** | `admin` / `Admin@12345` -> JWT with role `admin`<br>`student1` / `Student@123` -> JWT with role `student`<br>`student2` / `Student@123` -> JWT with role `student`. |
| **7** | 18 automated tests pass | Executed `python -m pytest -v --cov=app` | ✅ **Verified** | Real test execution: `18 passed, 1 warning in 6.06s` with 69% total statement coverage. |
| **8** | Listed endpoints exist | Queried FastAPI `app.openapi()['paths']` | ✅ **Verified** | All 39 endpoints exist across auth, students, questions, examinations, attempts, results, and categories/subjects. |
| **9** | Server-authoritative timer | Checked `attempt.server_deadline` in DB and `GET /api/v1/attempts/{id}/status` | ✅ **Verified** | Remaining seconds are computed dynamically: `int((server_deadline - utcnow).total_seconds())`. Client cannot supply or alter deadline. |
| **10** | Autosave persists after refresh | Saved answer via `PUT /attempts/{id}/answer`, called `POST /attempts/start` (resume) | ✅ **Verified** | Answers stored in `student_answers` table with unique constraint on `(attempt_id, question_id)` and reloaded on session resume. |
| **11** | Submission is idempotent | Called `POST /attempts/{id}/submit` consecutively on the same attempt | ✅ **Verified** | First call changes status to `submitted` and grades; second call safely returns existing `Result` record without re-grading or duplicating scores. |
| **12** | Auto-grading with negative marking is accurate | Hand-calculated: Q1 (+2.0 marks), Q2 (-0.5 penalty) => Expected Score: 1.5 / 4.0 | ✅ **Verified** | Backend returned exact score: `obtained_marks: 1.5`, `total_marks: 4.0`, `percentage: 37.5%`, `is_passed: false`. |
| **13** | Question shuffling | Inspected `Examination.shuffle_questions` flag and attempt questions ordering | ⚠️ **Partial** | The column and flag exist on the model and exam creation UI; however, randomization per attempt was not using a seeded shuffle algorithm. **To be completed in Core Fixes.** |
| **14** | Question palette colors (Green, Red, Purple, Grey) | Verified in `frontend/student/examination.py` and rendered UI | ✅ **Verified** | Palette accurately shows: Green (`Answered`), Red (`Visited, Unanswered`), Purple (`Marked for Review`), Grey (`Not Visited`). |
| **15** | Plotly analytics (pass/fail, score distribution) | Tested `admin/dashboard.py` and `admin/results.py` | ✅ **Verified** | Pie/donut charts for pass/fail ratio, bar chart for difficulty, and histogram for score distributions render correctly. |
| **16** | Role-based access control | Sent student JWT to `/api/v1/students/` and verified 403 Forbidden | ⚠️ **Partial** | Verified on tested endpoint; need comprehensive test matrix asserting 403 on **every single** admin endpoint. |
| **17** | Correct answers are not leaked | Inspected response payload of `POST /attempts/start` and question payloads | ✅ **Verified** | Schema `QuestionStudentResponse` strictly strips `correct_option` and `explanation`. |
| **18** | Deployment config valid | Reviewed `render.yaml` and deployment steps | 🔒 **Security Issue** | **Finding:** `render.yaml` was configured to run `seed_demo_data` on build in production, which would inject demo students and known passwords into a production DB. Must separate production admin seed from demo data. |

---

## Summary of Findings

- **Total Claims Audited:** 18
- **Fully Verified (✅):** 15
- **Partial / Improvement Needed (⚠️):** 2 (Question shuffling determinism, multi-endpoint RBAC test matrix)
- **Security Issue (🔒):** 1 (Production build command seeding demo data)
