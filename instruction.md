# Antigravity Task: Verify, Audit and Complete ApexExam

**Project:** Designing of Online Examination Portal with Question Bank of Different Examinations
**Known stack (from your README):** FastAPI + Pydantic v2 + SQLAlchemy 2.0 + Alembic + PostgreSQL (SQLite fallback) + JWT/bcrypt + Streamlit + Plotly + HTTPX + Pytest

> Usage: save this file in the project root (`Minor/`) and tell Antigravity:
> **"Read ANTIGRAVITY_VERIFY_AND_COMPLETE.md and execute it step by step. Do not trust the README; verify everything by running the code."**

---

## 0. Role and Rules

You are a senior full-stack engineer and auditor. `README.md` describes the project, but **a README written by an AI can claim things that are not true**. Treat every statement in it as a *claim to be proven*, not a fact.

Rules:
- Verify by **running** code, tests, and API calls. Quote real output, not assumptions.
- Label every finding: ✅ Verified working, ⚠️ Partial, ❌ Missing/Not true, 🐞 Bug, 🔒 Security issue.
- Make minimal, targeted changes. Do not rewrite working code.
- Log every changed file and the reason in `CHANGELOG_AUDIT.md`.
- Never commit secrets. Keep `.env.example` current.
- Do not break the existing 18 passing tests. Add new tests for every fix or feature you add.

---

## 1. Verify the README Claims

Create `docs/01_README_CLAIMS_VERIFICATION.md` with a table: **Claim → How you verified → Result → Notes**.

Verify each of these:

| # | Claim in README | What to check |
|---|-----------------|---------------|
| 1 | Setup works with the given commands | Fresh virtualenv, run the install, migrate, seed, backend, and frontend commands exactly as written. Record any failure. |
| 2 | 10 database entities exist | List the real tables from the DB. Compare to the README list. |
| 3 | SQLite fallback works when `DATABASE_URL` is unset | Unset it, run migrations, start the app. |
| 4 | Alembic migrations are complete | `alembic upgrade head` on an empty DB, then `alembic check` (or autogenerate) to confirm models and migrations match. Test `downgrade` too. |
| 5 | Seeders create admin, 2 students, subjects, questions, exams | Count rows after seeding. Run seeders **twice** to confirm they are idempotent. |
| 6 | Demo credentials work | Log in with all three accounts through the API and the UI. |
| 7 | 18 tests pass | Run `python -m pytest -v --cov=app`. Paste the real output and coverage %. |
| 8 | All listed endpoints exist | Compare README endpoint list to `/openapi.json`. List extra and missing endpoints. |
| 9 | Server-authoritative timer | Confirm the deadline is stored server-side and `/status` computes remaining time from server time. Confirm the client cannot extend it. |
| 10 | Autosave persists after refresh | Answer questions, reload the Streamlit page, confirm answers return. |
| 11 | Submit is idempotent | Call submit twice; score must not change or duplicate. |
| 12 | Auto-grading with negative marking is correct | Hand-calculate a sample attempt and compare. |
| 13 | Question shuffling | Confirm whether shuffling is actually implemented, and whether it is stable per attempt (same order after refresh). |
| 14 | Question palette colors (Green, Red, Purple, Grey) | Confirm in the student UI, including "Marked for Review". |
| 15 | Plotly analytics (pass/fail, score distribution) | Confirm charts render with real data. |
| 16 | Role-based access control | Student token must get 403 on **every** admin endpoint, not just the one tested. |
| 17 | Correct answers are not leaked | Inspect the exam-taking API responses (start, resume, questions). The `is_correct` field and explanations must **not** appear before submission. |
| 18 | Deployment config (`render.yaml`, Render commands) is valid | Review it for correctness and flag risks (see Section 5). |

---

## 2. Backend Audit

Create `docs/02_BACKEND_AUDIT.md`.

### 2.1 Endpoint Inventory
Generate a table from the live OpenAPI schema:

| Method | Route | Auth | Role | Tested by a pytest? | Manually verified? | Status |
|--------|-------|------|------|---------------------|--------------------|--------|

List every endpoint that has **no automated test**.

### 2.2 Code Quality and Security Checklist
- [ ] `SECRET_KEY`: is there an insecure default in `config.py`? The app must refuse to start in production with a default key.
- [ ] JWT: expiry set, algorithm pinned, token invalidation on student deactivation.
- [ ] Password rules and bcrypt rounds; change-password endpoint exists?
- [ ] CORS: README suggests `ALLOWED_ORIGINS=*`. Flag this and restrict to the frontend URL in production.
- [ ] Rate limiting / brute-force protection on `/auth/login`.
- [ ] Input validation: lengths, ranges (marks, duration, negative marks), at least one correct option, no duplicate options.
- [ ] SQL injection safety (only ORM or parameterized queries).
- [ ] Pagination on every list endpoint, with a maximum page size.
- [ ] Consistent error format and proper status codes (401, 403, 404, 409, 422).
- [ ] Logging of login, publish, submit; no passwords or tokens in logs.
- [ ] Timezone handling: all datetimes stored in UTC and compared in UTC.
- [ ] Concurrency: two simultaneous `start` or `submit` calls for the same attempt must not create duplicates (unique constraints and transactions).
- [ ] Attempt expiry: if a student closes the browser and never submits, is the attempt **automatically** finalized after the deadline (on next request, or by a background job)? If not, mark ❌ and fix.
- [ ] Can a student start an exam outside its start/end window or when it is unpublished? Test it.
- [ ] Can a student access another student's result or attempt by changing the ID in the URL? (Must be 403/404.)
- [ ] Can an admin edit or delete a question or exam that already has attempts, corrupting past results? Define and enforce the rule (e.g., soft delete, snapshot of marks at attempt time).

---

## 3. Database Audit and Completion

Create `docs/03_DATABASE_DESIGN.md`. The project already has migrations and seeders, so **compare, do not rebuild**.

### 3.1 Gap Analysis
Compare the existing tables against this recommended design and fill the table:

| Recommended table | Exists? | Equivalent in current schema | Action |
|-------------------|---------|------------------------------|--------|
| users (+ role) | | | |
| students (profile: roll no, etc.) | | | |
| exam_categories | | | |
| subjects | | | |
| **topics** (subject → topic) | | | Add if missing, link questions to topics |
| questions | | | |
| question_options (separate rows, `is_correct`) | | | |
| examinations | | | |
| **exam_sections** (optional) | | | Add only if sections are needed |
| exam_questions (order, marks override) | | | |
| **exam_assignments** (which students may take which exam) | | | Add if every published exam is visible to all students |
| examination_attempts | | | |
| attempt_answers (selected option, marked_for_review, time spent) | | | |
| results (score, %, correct/wrong/unanswered, pass/fail) | | | |
| **audit_logs** | | | Add |

### 3.2 Schema Quality Checks
- [ ] Primary keys, foreign keys, and `ON DELETE` rules are sensible.
- [ ] Unique constraints: `(attempt_id, question_id)`, `(exam_id, question_id)`, `(exam_id, student_id, attempt_no)`, student roll number, username, email.
- [ ] Indexes on foreign keys and filter columns (subject, difficulty, exam, student).
- [ ] Check constraints: marks ≥ 0, duration > 0, end_time > start_time, passing_marks ≤ total_marks.
- [ ] The question's marks, negative marks, and correct options are **snapshotted** or protected so editing the bank later does not change old results.
- [ ] Soft delete (`is_active`) used where history must be kept.

### 3.3 Implementation
- [ ] Add every missing table/column through **new Alembic migrations** (never edit old ones).
- [ ] Test migrations on SQLite **and** PostgreSQL (use a local Postgres or Docker).
- [ ] Add an ER diagram (Mermaid `erDiagram`) to `docs/03_DATABASE_DESIGN.md`, generated from the real models.

### 3.4 Seed Data Improvements
Keep the existing seeders, but make sure they provide:
- [ ] Categories: JEE Main, NEET, GATE, UPSC Prelims, SSC CGL, Class 10 Board, Campus Placement.
- [ ] 3+ subjects per category and 3+ topics per subject.
- [ ] **100+ questions** with a mix of easy/medium/hard, explanations, and varied marks/negative marks.
- [ ] 3 exams: one live now, one scheduled, one closed with completed attempts and results.
- [ ] 5+ demo students.
- [ ] Idempotent (safe to run twice).
- [ ] **Separate** `seed_admin` (safe for production) from `seed_demo_data` (development/demo only).

---

## 4. Frontend (Streamlit) Audit

Create `docs/04_FRONTEND_AUDIT.md`.

### 4.1 Page Inventory
| Page | Role | Calls which API? | Works? | Issues |
|------|------|------------------|--------|--------|

Cover: login, admin dashboard, student management, question bank, examinations, results/analytics, student dashboard, exam catalog, live exam, scorecard.

### 4.2 Checklist
- [ ] Is the JWT held only in `st.session_state`? What happens on browser refresh: does the student get logged out mid-exam? Document and handle it gracefully (resume the attempt after re-login).
- [ ] Is the countdown driven by the **server's** remaining seconds on every refresh and not by a local clock?
- [ ] Is there auto-submit when time reaches zero in the UI, and does it match the server's decision?
- [ ] Does the exam page survive network errors (retry, message, no lost answers)?
- [ ] Are admin pages blocked for students, and student pages blocked for admins, at the UI level (the API is the real guard, but the UI should be correct too)?
- [ ] Question bank UI: create/edit/delete, filter by subject/difficulty/keyword, pagination.
- [ ] Is there bulk import of questions (CSV/Excel)? If not, mark ❌ (see Section 6).
- [ ] Exam creation UI: pick questions from the bank, set marks, duration, schedule, shuffle flags, publish.
- [ ] Result page: score, negative marking breakdown, per-question review with explanations.
- [ ] Loading, empty, and error states on every page; no raw Python tracebacks shown to users.
- [ ] Any hard-coded API URL, dummy data, or buttons that do nothing? List them with file and line.
- [ ] Layout on a mobile-width browser.

---

## 5. Deployment Review

Create `docs/05_DEPLOYMENT_REVIEW.md`. Check `render.yaml`, the README deployment steps, and the config files. Flag and fix:

- [ ] **Build command runs `seed_demo_data` in production.** This inserts demo students with known passwords into a live database. Change it so production seeds only the admin, and demo data is optional behind a flag (e.g., `SEED_DEMO=true`).
- [ ] The default admin password `Admin@12345` is public in the README. Force reading the admin password from an environment variable and require a change on first login, or document that it must be changed.
- [ ] `--workers 4` on a small Render instance: confirm memory is sufficient, or reduce to 1 or 2.
- [ ] `ALLOWED_ORIGINS=*`: restrict to the Streamlit app URL.
- [ ] Neon connection requires `sslmode=require`; confirm the code works with Neon's pooled connection and scale-to-zero (first request latency, connection recycling with `pool_pre_ping=True`).
- [ ] Render free tier sleeps; document the cold-start delay for demos and suggest a health-check keep-alive or warming the API before presenting.
- [ ] `.env`, `minor.db`, and `__pycache__` are in `.gitignore`.
- [ ] Pinned dependency versions in both `requirements.txt` files.
- [ ] A `GET /health` endpoint that also checks the database connection.

---

## 6. Known Gaps to Check (Likely Missing)

For each item, state whether it exists. If ❌, classify it as **Core** (fix now) or **Roadmap** (document only).

| Feature | Priority |
|---------|----------|
| Per-student exam assignment (not every student sees every exam) | Core |
| Topic level under subjects | Core |
| Server-side auto-finalization of expired attempts | Core |
| Protection of correct answers until submission | Core |
| Edit/delete protection for questions used in attempted exams | Core |
| Rate limiting on login | Core |
| Bulk question import (CSV/Excel) with validation and error report | Roadmap (high) |
| Export results to CSV/PDF | Roadmap (high) |
| Question types beyond single-choice MCQ (multi-select, numeric, true/false) | Roadmap |
| Image/formula support in questions | Roadmap |
| Auto-generate exam from rules (e.g., 5 easy + 5 hard from Physics) | Roadmap |
| Student self-registration and password reset | Roadmap |
| Anti-cheating signals (tab-switch count, fullscreen) | Roadmap |
| Rank/percentile and subject-wise performance analysis | Roadmap |
| Audit log of admin actions | Roadmap |

Implement all **Core** items. Add tests for each.

---

## 7. End-to-End Test Script

Write `tests/test_e2e_flow.py` (backend, using TestClient) that proves this whole flow in one run, and record results in `docs/06_E2E_REPORT.md`:

1. Admin logs in.
2. Creates category → subject → topic.
3. Creates 10 questions with different marks and negative marks.
4. Creates an exam from them, with a window active now, and publishes it.
5. Admin creates a student and assigns the exam.
6. Student logs in, sees the exam, and starts it.
7. Answers some correctly, some wrongly, leaves some blank, marks one for review.
8. Simulates a page refresh: resume returns the same answers and the same question order.
9. Submits; submits again (idempotency check).
10. Result matches a **hand-computed** expected score, including negative marking.
11. Another student cannot see this student's result (403/404).
12. A student cannot call any admin endpoint (403).
13. An attempt left open past the deadline is finalized with the correct score.
14. Admin sees the exam in analytics with correct pass/fail counts.

Also do one **manual** run of the same flow through the Streamlit UI and note any step that fails.

---

## 8. Final Deliverables

| File | Purpose |
|------|---------|
| `docs/01_README_CLAIMS_VERIFICATION.md` | Which README claims are true or false |
| `docs/02_BACKEND_AUDIT.md` | Endpoints, security, bugs |
| `docs/03_DATABASE_DESIGN.md` | Gap analysis, ER diagram, migration notes |
| `docs/04_FRONTEND_AUDIT.md` | Pages, issues |
| `docs/05_DEPLOYMENT_REVIEW.md` | Deployment risks and fixes |
| `docs/06_E2E_REPORT.md` | End-to-end flow results |
| `docs/07_FINAL_STATUS_REPORT.md` | Summary (below) |
| `CHANGELOG_AUDIT.md` | Every change and why |
| `README.md` | Corrected: remove false claims, update test output with the real run, update tables and endpoints |

### `docs/07_FINAL_STATUS_REPORT.md` must contain
1. **Completion table** (Module → % → status): Auth, Student Management, Question Bank, Exam Management, Exam Engine, Grading, Results/Analytics, Admin UI, Student UI, Database, Security, Deployment.
2. **Verified working** (with evidence).
3. **Broken and fixed** in this session.
4. **Still missing or partial** (prioritized, with effort S/M/L).
5. **Known risks** for the live demo and for production.
6. **Plain-language explanation** of the whole system for a non-programmer: who the users are, what each can do, and how a question travels from the bank to an exam to a score.
7. **Viva preparation:** 15 likely examiner questions with short answers, including: Why FastAPI plus Streamlit? How is the timer secured? How is negative marking calculated? Why Alembic? How are passwords stored? What happens if the internet drops mid-exam? What are the limitations of this project? What would you add next?
8. **Demo script:** a 10-minute step-by-step presentation plan with exact clicks and accounts, plus a backup plan if the live deployment is down (run locally with SQLite).

---

## 9. Execution Order

1. Fresh environment setup (README commands) → 2. Run the 18 tests → 3. Verify README claims → 4. Backend audit → 5. Database gap analysis → 6. Frontend audit → 7. Deployment review → 8. Fix **Core** items with new migrations and tests → 9. Write and run the E2E test → 10. Update README and write the reports.

When finished, reply with a summary of under 20 lines: what was true, what was false, what you changed, test results (real numbers), and the top 5 remaining risks.