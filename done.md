# 📘 PROJECT HANDOFF DOSSIER (`done.md`)

> **For Claude / Future AI Engineers:**  
> This document provides an exhaustive, production-grade technical summary of the entire **Online Examination Portal with Question Bank Management** codebase (`Minor/`). It documents every architectural decision, database model, API endpoint, frontend view, security mechanism, bug fix, test suite, and operational command so you can immediately understand, maintain, or extend this application without reverse-engineering.

---

## 1. Executive Summary

- **Project Name:** ApexExam — Online Examination Portal with Question Bank Management
- **Repository Path:** `E:\Minor`
- **Application Type:** Full-stack Web Application (Decoupled REST API + Reactive Streamlit UI)
- **Primary Backend Stack:** Python 3.11, FastAPI, SQLAlchemy 2.0 (ORM), Pydantic v2, Alembic (Migrations), JWT (`pyjwt`), Bcrypt (`passlib`), HTTPX / Requests
- **Primary Frontend Stack:** Streamlit 1.40+, Plotly Express & Graph Objects, Custom CSS (`frontend/css/style.css`)
- **Database Architecture:** Dual-dialect engine:
  - **Production:** Managed PostgreSQL (e.g. Neon Serverless / Render Postgres) with SSL & connection pooling.
  - **Local Development / Testing:** SQLite 3 (`backend/minor.db`) with automatic absolute path resolution and zero configuration required.
- **Current Alembic Revision:** `400fa39c2377` (`Add topics exam_assignments and audit_logs`)
- **Test Suite Status:** **23 automated tests passing (100% success rate, 69% code coverage)** including comprehensive unit, integration, topic taxonomy, private exam assignment, rate limiting, audit logging, and 14-step E2E portal lifecycle tests.
- **UI Design System:** Modern Enterprise SaaS aesthetic powered by `Plus Jakarta Sans`, `JetBrains Mono`, CSS design tokens, top-accent metric cards, pill badges, and live JS timer.
- **Active Local Services:**
  - FastAPI Backend: `http://127.0.0.1:8000` (Docs: `http://127.0.0.1:8000/docs`)
  - Streamlit Frontend: `http://localhost:8501`

---

## 2. Relational Database Architecture (13 Entities)

The database schema is defined using SQLAlchemy 2.0 declarative models in `backend/app/models/` and migrated via Alembic.

### Entity Relationship Map

```
users (Base Auth, Role: admin/student)
  ├── students (1-to-1 Profile: student_id roll no, department, phone)
  │     ├── exam_assignments (Enrollment in private/assigned-only exams)
  │     ├── examination_attempts (Test sessions with server-side deadlines)
  │     │     ├── student_answers (Selected options & review markers)
  │     │     └── results (1-to-1 Attempt evaluation, percentage, pass/fail)
  │     └── results (Historical scores)
  │
  ├── categories (Streams: GATE CSE, JEE, NEET, UPSC, Campus Placement)
  │     ├── subjects (Academic courses: OS, DBMS, DSA, Networks, Physics...)
  │     │     ├── topics (Granular topics: Deadlocks, Virtual Memory, B-Trees...)
  │     │     │     └── questions (MCQs with marks, penalty, explanation)
  │     │     └── questions
  │     └── examinations
  │
  ├── examinations (Exam rules, duration, dates, is_assigned_only, pass %)
  │     ├── examination_questions (Junction: question_id, marks, negative_marks, order)
  │     ├── exam_assignments (Enrolled student profiles)
  │     ├── examination_attempts
  │     └── results
  │
  └── audit_logs (Immutable audit trail: action, target, user, IP, timestamp)
```

### Table Breakdown

1. **`users` (`backend/app/models/user.py`):**
   - Columns: `id` (PK), `username` (UK), `email` (UK), `hashed_password`, `role` (`admin` or `student`), `is_active`, `created_at`, `updated_at`.
   - Passwords hashed via bcrypt (`passlib.context.CryptContext(schemes=["bcrypt"])`).
2. **`students` (`backend/app/models/student.py`):**
   - Columns: `id` (PK), `user_id` (FK `users.id`, UK, 1-to-1), `student_id` (Roll No/Enrollment ID, UK), `full_name`, `phone`, `department`, `created_at`, `updated_at`.
3. **`categories` (`backend/app/models/category.py`):**
   - Columns: `id` (PK), `name` (UK), `description`, `created_at`.
4. **`subjects` (`backend/app/models/subject.py`):**
   - Columns: `id` (PK), `name`, `code` (UK), `category_id` (FK `categories.id`), `description`, `created_at`.
5. **`topics` (`backend/app/models/topic.py`):**
   - Columns: `id` (PK), `subject_id` (FK `subjects.id`, cascade delete), `name`, `code`, `description`, `created_at`.
6. **`questions` (`backend/app/models/question.py`):**
   - Columns: `id` (PK), `subject_id` (FK `subjects.id`), `topic_id` (FK `topics.id`, nullable, ondelete SET NULL), `category_id` (FK `categories.id`), `question_text`, `option_a`, `option_b`, `option_c`, `option_d`, `correct_option` ('A', 'B', 'C', 'D'), `explanation`, `marks`, `negative_marks`, `difficulty` ('easy', 'medium', 'hard'), `is_active`, `created_by` (FK `users.id`), `created_at`, `updated_at`.
7. **`examinations` (`backend/app/models/examination.py`):**
   - Columns: `id` (PK), `title`, `code` (UK), `description`, `category_id` (FK), `subject_id` (FK), `duration_minutes`, `total_marks`, `pass_percentage`, `start_time`, `end_time`, `is_active`, `is_published`, `is_assigned_only` (Boolean, default False, server_default text('0')), `shuffle_questions`, `result_release_policy` ('immediate', 'after_exam_end', 'manual'), `created_by` (FK), `created_at`, `updated_at`.
8. **`examination_questions` (`backend/app/models/examination.py`):**
   - Columns: `id` (PK), `examination_id` (FK `examinations.id`, cascade delete), `question_id` (FK `questions.id`), `marks`, `negative_marks`, `question_order`.
9. **`exam_assignments` (`backend/app/models/assignment.py`):**
   - Columns: `id` (PK), `examination_id` (FK `examinations.id`, cascade delete), `student_id` (FK `students.id`, cascade delete), `assigned_at`.
   - Unique Constraint: `UniqueConstraint('examination_id', 'student_id', name='uq_exam_student_assignment')`.
10. **`examination_attempts` (`backend/app/models/attempt.py`):**
    - Columns: `id` (PK), `examination_id` (FK), `student_id` (FK `students.id`), `started_at`, `submitted_at`, `server_deadline`, `status` ('in_progress', 'submitted', 'timed_out'), `ip_address`.
11. **`student_answers` (`backend/app/models/attempt.py`):**
    - Columns: `id` (PK), `attempt_id` (FK `examination_attempts.id`, cascade delete), `question_id` (FK `questions.id`), `selected_option` ('A', 'B', 'C', 'D', or NULL), `is_marked_for_review` (Boolean), `answered_at`.
12. **`results` (`backend/app/models/result.py`):**
    - Columns: `id` (PK), `attempt_id` (FK `examination_attempts.id`, UK, 1-to-1), `student_id` (FK `students.id`), `examination_id` (FK `examinations.id`), `total_questions`, `attempted_questions`, `correct_answers`, `incorrect_answers`, `unattempted_questions`, `total_marks`, `obtained_marks`, `percentage`, `is_passed`, `evaluated_at`.
13. **`audit_logs` (`backend/app/models/audit_log.py`):**
    - Columns: `id` (PK), `user_id` (FK `users.id`, nullable, ondelete SET NULL), `action` (e.g. 'LOGIN_SUCCESS', 'LOGIN_FAILED'), `target_type`, `target_id`, `details`, `ip_address`, `created_at`.

---

## 3. Inventory of Files Created & Modified

### A. Database & Migrations
- `backend/app/models/topic.py` *(New)*: SQLAlchemy model for topic hierarchy under subjects.
- `backend/app/models/assignment.py` *(New)*: SQLAlchemy model for candidate-to-private-exam enrollment.
- `backend/app/models/audit_log.py` *(New)*: SQLAlchemy model for audit records.
- `backend/app/models/examination.py` *(Modified)*: Added `is_assigned_only`, `server_default=text('0')`, and relationships for `assignments`.
- `backend/app/models/question.py` *(Modified)*: Added `topic_id` foreign key and `topic` relationship.
- `backend/app/models/subject.py` *(Modified)*: Added `topics` relationship.
- `backend/app/models/student.py` *(Modified)*: Added `assignments` relationship.
- `backend/app/models/__init__.py` *(Modified)*: Exported all 13 models.
- `backend/app/database.py` *(Modified)*: Added `MetaData(naming_convention=convention)` to support named constraints on SQLite and PostgreSQL.
- `backend/alembic/env.py` *(Modified)*: Enabled `render_as_batch=True` for SQLite schema alterations.
- `backend/alembic/versions/400fa39c2377_add_topics_exam_assignments_and_audit_.py` *(New)*: Clean Alembic migration script.

### B. Backend Schemas, Services & Routers
- `backend/app/schemas/topic.py` *(New)*: `TopicBase`, `TopicCreate`, `TopicUpdate`, `TopicResponse`.
- `backend/app/schemas/assignment.py` *(New)*: `ExamAssignRequest`, `ExamAssignmentResponse`.
- `backend/app/schemas/question.py` *(Modified)*: Added `topic_id` and `topic_name` across `QuestionBase`, `QuestionUpdate`, `QuestionAdminResponse`, `QuestionStudentResponse`.
- `backend/app/schemas/examination.py` *(Modified)*: Added `is_assigned_only` flag across `ExaminationBase`, `ExaminationUpdate`, `ExaminationAdminResponse`, `ExaminationStudentCard`.
- `backend/app/services/topic_service.py` *(New)*: Topic CRUD operations, duplicate prevention per subject.
- `backend/app/services/audit_service.py` *(New)*: `log_audit()` and `get_audit_logs()`.
- `backend/app/utils/rate_limiter.py` *(New)*: Thread-safe sliding-window `InMemoryRateLimiter(max_requests=10, window_seconds=60)`.
- `backend/app/routers/topics.py` *(New)*: REST endpoints for topic management (`GET`, `POST`, `PUT`, `DELETE`).
- `backend/app/routers/audit.py` *(New)*: Admin endpoint `GET /audit-logs/` with pagination and filtering.
- `backend/app/routers/auth.py` *(Modified)*: Integrated rate limiter and audit logging for failed/successful logins.
- `backend/app/services/question_service.py` *(Modified)*: Added `topic_id` filtering and attempt protections (blocks editing options/marks or deleting questions present in attempted exams).
- `backend/app/routers/questions.py` *(Modified)*: Added `topic_id` query parameter.
- `backend/app/services/exam_service.py` *(Modified)*: Added `is_assigned_only` filtering in `get_student_available_exams` and assignment methods (`assign_students_to_exam`, `unassign_student_from_exam`, `get_exam_assignments`).
- `backend/app/routers/examinations.py` *(Modified)*: Added `POST /{id}/assign`, `GET /{id}/assignments`, `DELETE /{id}/assign/{student_id}`.
- `backend/app/services/attempt_service.py` *(Modified)*: Added `is_assigned_only` permission check on attempt start, included `topic_name` in delivered questions, and added `sweep_expired_attempts(db)`.
- `backend/app/routers/attempts.py` *(Modified)*: Added `POST /attempts/sweep-expired`.
- `backend/app/main.py` *(Modified)*: Registered `topics.router` and `audit.router`, added expired attempt sweeping to lifespan startup.

### C. Seed Data & Deployment Configuration
- `backend/app/utils/seed_demo_data.py` *(Extensively Expanded)*: Seeds 151 questions across 7 categories, 12 subjects, and 21 topics, 4 diverse examinations, and 5 students. 100% idempotent.
- `backend/app/config.py` *(Modified)*: Added `ENVIRONMENT` setting and security warnings when running with default secret keys in production.
- `render.yaml` *(Modified)*: Configured dual services (FastAPI Backend + Streamlit Frontend) with dynamic port binding and env linking.
- `frontend/.env.example` *(New)*: Sample configuration for Streamlit frontend.

### D. Frontend Streamlit UI
- `frontend/api/questions.py` *(Modified)*: Added topic endpoints and `topic_id` question filter.
- `frontend/api/exams.py` *(Modified)*: Added assignment management endpoints (`assign_students_to_exam`, `get_exam_assignments`, `unassign_student_from_exam`).
- `frontend/admin/question_bank.py` *(Modified)*: Integrated topic selection on question creation, topic filtering in browse tab, and topic management in taxonomies.
- `frontend/admin/examinations.py` *(Modified)*: Added "Private / Enrolled Only" exam toggle and Candidate Enrollment management UI.

### E. Tests & Documentation
- `backend/tests/test_core_enhancements.py` *(New)*: Tests Topic CRUD, private exam assignments, and audit logs.
- `backend/tests/test_e2e_flow.py` *(New)*: Comprehensive 14-step automated lifecycle test.
- `docs/01_README_CLAIMS_VERIFICATION.md` *(New)*: Audit matrix verifying original README claims.
- `docs/02_BACKEND_AUDIT.md` *(New)*: Detailed route, schema, and security audit.
- `docs/03_DATABASE_DESIGN.md` *(New)*: Relational schema, Mermaid ER diagram, gap analysis.
- `docs/04_FRONTEND_AUDIT.md` *(New)*: Complete frontend page inventory and state resilience audit.
- `docs/05_DEPLOYMENT_REVIEW.md` *(New)*: Cloud architecture on Render + Neon, cold start mitigation.
- `docs/06_E2E_REPORT.md` *(New)*: Step-by-step test execution log of the 14-step automated flow.
- `docs/07_FINAL_STATUS_REPORT.md` *(New)*: Project scorecard, 15 Viva defense Q&As, 10-minute demo script, and layman explanation.
- `CHANGELOG_AUDIT.md` *(New)*: Audit log of all changes.
- `README.md` *(Modified)*: Master documentation updated to reflect actual code state.

---

## 4. Key Architectural Mechanisms & Problem Solutions

### 1. Dual Dialect Portability (PostgreSQL & SQLite)
- **Challenge:** SQLite `ALTER TABLE` fails when adding foreign keys or non-null columns without server defaults.
- **Solution:** 
  1. In `app/database.py`, configured a comprehensive `MetaData(naming_convention=convention)` specifying naming formats for indexes, unique constraints, check constraints, foreign keys, and primary keys.
  2. In `alembic/env.py`, set `render_as_batch=True`.
  3. In `app/models/examination.py`, set `server_default=text('0')` for the new boolean column `is_assigned_only`.

### 2. Candidate Exam Assignment & Access Control
- **Challenge:** Administrators need to restrict sensitive assessments, scholarship tests, or re-sits to specific candidates.
- **Solution:**
  - Added `examinations.is_assigned_only` boolean.
  - Added `exam_assignments` join table with a unique constraint on `(examination_id, student_id)`.
  - In `exam_service.get_student_available_exams`: if `is_assigned_only = True`, the exam is excluded from the listing unless the candidate is enrolled.
  - In `attempt_service.start_or_resume_exam`: if an unassigned student attempts to start, the server returns HTTP 403 Forbidden.

### 3. Server-Authoritative Timer & Anti-Cheat
- **Challenge:** Frontend JavaScript timer values can be altered by inspecting browser variables.
- **Solution:**
  - When an attempt begins, `started_at` is set to `datetime.now(timezone.utc)` and `server_deadline = started_at + duration_minutes`.
  - On every answer save and on submission, the server compares the current server timestamp against `server_deadline`.
  - Pydantic schema `QuestionStudentResponse` strips `correct_option` and `explanation` from delivered questions, preventing browser DevTools inspection.

### 4. Page Refresh Resilience & Real-Time Answer Persistence
- **Challenge:** Streamlit re-executes Python scripts from top to bottom on user interaction; candidates refreshing their browser must not lose answers.
- **Solution:**
  - Selecting an option in the UI triggers an immediate background `PUT /attempts/{id}/answer` saving the choice to `student_answers` in the database.
  - Calling `POST /attempts/start` for an active attempt is idempotent: it retrieves previously chosen options and review markers from the database, reloading the candidate's exact state.

### 5. Server-Side Auto-Finalization of Abandoned Sessions
- **Challenge:** Candidates who close their browser tab without submitting remain in `in_progress` status.
- **Solution:**
  - `sweep_expired_attempts(db)` in `app/services/attempt_service.py` finds all `in_progress` attempts where `server_deadline < utcnow`, grades their saved answers, and marks `status = 'timed_out'`.
  - This sweep runs automatically on FastAPI startup via the `lifespan` context manager and can be invoked on demand via `POST /attempts/sweep-expired`.

### 6. Question Bank Integrity Guard
- **Challenge:** Deleting or changing the correct answer of a question that has already been attempted corrupts existing grade history.
- **Solution:**
  - In `question_service.py`, `delete_question()` and `update_question()` inspect whether the question is linked to examinations that have student attempts.
  - If attempts exist, deleting or modifying options, correct answer, or marks is blocked with an HTTP 400 Bad Request.

### 7. Built-in Online Question Bank Importer (ExamSIDE Scraper)
- **Challenge:** Populating high-quality competitive questions manually is time-consuming.
- **Solution:**
  - Implemented `importer_service.py` and `POST /questions/import-online`.
  - Connects to `https://questions.examside.com/`, parses HTML with BeautifulSoup, extracts question text, options A-D, answer keys, and solutions, and inserts them idempotently into the question bank under the designated subject.

---

## 5. Current Database State & Seed Data

### Row Counts in `backend/minor.db`:
- **Users:** 7 (1 admin + 6 students)
- **Students:** 6 (Profiles with roll numbers)
- **Categories:** 7 (GATE CSE, JEE Main, NEET Medical, UPSC, Campus Placement, Computer Science, Private Track)
- **Subjects:** 12 (Operating Systems, DBMS, DSA, Computer Networks, Physics, Chemistry, Biology, Indian Polity, Quantitative Aptitude, etc.)
- **Topics:** 21 (Deadlocks, Virtual Memory, CPU Scheduling, SQL, Transactions, B+ Trees, BSTs, Graphs, Dynamic Programming, IP Addressing, etc.)
- **Questions:** **151 verified MCQs** with marks, penalties, and explanations
- **Examinations:** 6 (including 1 Live/Active, 1 Scheduled Future, 1 Closed with Result, and 1 Private/Assigned-Only)
- **Exam Assignments:** 2
- **Results:** 2

### Default Demo Credentials

| Role | Username | Password | Details |
|---|---|---|---|
| **Administrator** | `admin` | `Admin@12345` | Full administrative access to question bank, exams, students, audit logs |
| **Student 1** | `student1` | `Student@123` | Roll No: `CS-2026-001` (Alex Turner) — Enrolled in Private Exam & completed Campus Placement exam (42.5%) |
| **Student 2** | `student2` | `Student@123` | Roll No: `CS-2026-002` (Sarah Connor) — Enrolled in Private Exam |
| **Student 3** | `student3` | `Student@123` | Roll No: `EC-2026-003` (Rahul Sharma) |
| **Student 4** | `student4` | `Student@123` | Roll No: `EE-2026-004` (Priya Patel) |
| **Student 5** | `student5` | `Student@123` | Roll No: `ME-2026-005` (Amit Verma) |

---

## 6. Testing & Automated Verification

### Running Tests

```bash
cd backend
python -m pytest -v --cov=app
```

### Complete Test Suite Inventory (22 Tests)

```
tests/test_auth.py
  ├── test_login_success                             PASSED
  ├── test_login_invalid_password                    PASSED
  ├── test_login_nonexistent_user                    PASSED
  ├── test_get_me_endpoint                           PASSED
  ├── test_get_me_unauthorized                       PASSED
  └── test_student_cannot_access_admin_endpoints     PASSED (RBAC)

tests/test_students.py
  ├── test_create_student_success                    PASSED
  ├── test_create_duplicate_student_id_fails         PASSED (Unique Roll No)
  ├── test_search_and_list_students                  PASSED
  ├── test_update_student                            PASSED
  └── test_deactivate_student                        PASSED

tests/test_questions.py
  ├── test_create_and_get_question                   PASSED
  └── test_filter_questions                          PASSED

tests/test_examinations.py
  ├── test_create_examination                        PASSED
  ├── test_invalid_exam_times_rejected               PASSED (Time validation)
  └── test_publish_examination                       PASSED

tests/test_exam_engine_and_results.py
  ├── test_student_available_exams                   PASSED
  ├── test_exam_attempt_lifecycle_and_evaluation     PASSED
  └── test_start_exam_returns_questions_and_enforces_assignment PASSED (403 guard & scrubbed fields)

tests/test_core_enhancements.py
  ├── test_topic_crud_and_question_association       PASSED
  ├── test_private_exam_assignment_flow              PASSED (403 block & enrollment)
  └── test_audit_log_generation                      PASSED (Audit trail verification)

tests/test_e2e_flow.py
  └── test_complete_14_step_e2e_portal_flow          PASSED (Full 14-step lifecycle)
```

**Result:** `23 passed, 1 warning in 8.04s (69% total coverage)`.

---

## 7. Enterprise SaaS UI/UX Design System

The application features a modern, clean, high-contrast SaaS UI theme:
- **Typography:** Google Fonts `Plus Jakarta Sans` for clean, professional UI copy and `JetBrains Mono` for exam timer digits and code badges.
- **Design Tokens:** Indigo primary (`#4f46e5`), soft indigo light background (`#eef2ff`), slate dark text hierarchy (`#0f172a`), emerald success (`#10b981`), amber warning (`#f59e0b`), rose danger (`#ef4444`).
- **Sidebar Navigation:** Streamlit radio options styled as rounded chip tabs with hover effects, active background highlights, and left accent indicators.
- **Micro-Interactions:** Subtle button gradients, soft shadows (`box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1)`), and smooth hover elevation transforms (`translateY(-1px)`).
- **Reusable Card & Badge Classes:**
  - Metric cards with top accent borders: `.metric-card-top-blue`, `.metric-card-top-green`, `.metric-card-top-indigo`, `.metric-card-top-amber`.
  - Badges: `.badge-primary`, `.badge-success`, `.badge-warning`, `.badge-danger`, `.badge-secondary`.
  - Exam statement container: `.question-statement-box` with soft slate background and high contrast text.
  - Exam timer: `.timer-box` and `.timer-digits` with monospaced digital font.
- **Header:** Brand logo badge (`⚡ ApexExam PORTAL`), candidate roll number chip, user profile display, role badge (`🏛️ ADMINISTRATOR` / `🎓 CANDIDATE`), and styled log out button.
- **Results View:** Hero score banner with soft background tint, percentage score, pass/fail badge, 4 distinct metric cards, and review cards.
- **Login Portal:** Glowing hero icon badge, high-contrast inputs, and structured copy-ready demo credentials cards.

---

## 7. Operating Instructions & Useful Commands

### 1. Run FastAPI Backend
```bash
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
- Health Endpoint: `http://127.0.0.1:8000/health`

### 2. Run Streamlit Frontend
```bash
cd frontend
python -m streamlit run app.py --server.port 8501
```
- Access in browser: `http://localhost:8501`

### 3. Apply Database Migrations
```bash
cd backend
python -m alembic upgrade head
```

### 4. Re-run Demo Seeding
```bash
cd backend
python -m app.utils.seed_admin       # Ensures default admin exists
python -m app.utils.seed_demo_data    # Seeds 151 questions, topics, exams, students (Idempotent)
```

---

## 8. Important Watchouts & Guidance for Future Work

1. **Python Path Resolution:** When executing one-liners or pytest, always run with working directory `backend` (or set `PYTHONPATH=backend`), because imports inside `app/` rely on `from app...`.
2. **SQLite DDL Constraints:** If you add new columns to existing models in the future, always specify `server_default=text('...')` if `nullable=False`, because SQLite's batch alter table will fail without a default value.
3. **Question Bank Importer:** The live online importer in `app/services/importer_service.py` connects to `https://questions.examside.com/`. It includes preset paths and supports custom paths. It uses an HTTP client timeout of 30 seconds to accommodate slow external networks.
4. **Pydantic v2 Migration:** All schemas use `model_config = ConfigDict(from_attributes=True)` and `@model_validator(mode="after")`. Do not use deprecated Pydantic v1 `class Config:` or `@root_validator`.
5. **Git History:** The master branch contains clean, descriptive commits documenting every evolution step. Check `git log` or `CHANGELOG_AUDIT.md` for historical reference.
6. **Streamlit Navigation Key Synchronization:** Whenever programmatic page redirection occurs (e.g., student clicking "Give Exam" / "Resume" or admin switching views), ensure that the widget key (`student_radio_nav` / `admin_radio_nav`) is synchronized with `student_nav` / `admin_nav` before the sidebar radio widget is rendered. Streamlit retains keyed widget state across script reruns, and without explicit synchronization, the retained radio widget state will overwrite the programmatically assigned page.
