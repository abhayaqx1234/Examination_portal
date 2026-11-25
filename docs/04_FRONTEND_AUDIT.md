# 04 — FRONTEND ARCHITECTURE & UI AUDIT

**Framework:** Streamlit 1.40+  
**Client Library:** HTTPX / Requests (`frontend/api/client.py`)  
**Visualization:** Plotly Express & Plotly Graph Objects  
**Styling:** Custom CSS injected via `frontend/css/style.css` (Navy Blue & Subtle Slate Theme)

---

## 1. Frontend Page Inventory & Navigation Structure

The application implements a role-based single-entry-point architecture in `frontend/app.py`. Session state maintains user authentication, role, profile details, and active test session variables.

```
frontend/
├── app.py                     # Entry point, role router, session lifecycle
├── config.py                  # API endpoints, color palette constants, title
├── api/                       # Modular HTTPX API client wrappers
│   ├── client.py              # Base HTTP requester, auth bearer injection, error normalization
│   ├── auth.py                # Login and user verification
│   ├── students.py            # Student CRUD operations
│   ├── questions.py           # Question bank, categories, subjects, topics, importer
│   ├── exams.py               # Exam lifecycle, scheduling, enrollments, attempts
│   └── results.py             # Results retrieval and dashboard metrics
├── admin/                     # Administrator Views
│   ├── dashboard.py           # Metrics summary, Plotly performance charts, activity feed
│   ├── students.py            # Add student, search, edit, status toggle
│   ├── question_bank.py       # Browse, filter by topic, add MCQ, online importer, taxonomies
│   ├── examinations.py        # Schedule exam, question selector, publish, enroll students
│   └── results.py             # Exam-wise performance breakdown, candidate scorecards
├── student/                   # Student Views
│   ├── dashboard.py           # Candidate profile, summary statistics, quick test link
│   ├── available_exams.py     # Active, upcoming, and past examination cards
│   ├── examination.py         # Live examination engine, countdown timer, question palette
│   └── results.py             # Performance scorecard, solutions review with explanations
└── css/
    └── style.css              # Custom badges, metric cards, palette definitions
```

---

## 2. Key Modules & Functional Review

### A. Authentication & Session Security
- **Role Routing:** `frontend/app.py` enforces immediate redirection to either the Admin Console or Student Portal upon successful JWT receipt.
- **Session Persistence:** `st.session_state.token` stores the bearer token; all outgoing requests automatically append `Authorization: Bearer <token>` in `frontend/api/client.py`.
- **Logout Cleanliness:** Logging out clears all session state keys and invokes `st.rerun()`, terminating all local state.

### B. Admin Console
1. **Analytics Dashboard (`admin/dashboard.py`):**
   - Displays 5 responsive metric cards: Total Students, Total Questions, Active Exams, Completed Exams, and Global Pass Rate.
   - Interactive Plotly visualizations: Pass vs. Fail distribution donut chart, subject-wise question bank breakdown.
2. **Question Bank (`admin/question_bank.py`):**
   - **Multi-Criteria Filtering:** Filter by Subject, Topic, Category, Difficulty, or search keywords in question text.
   - **Direct Online Importer:** ExamSIDE live scraper integration allows fetching competitive questions (GATE, JEE, etc.) and auto-inserting them into the local question bank.
   - **Hierarchical Taxonomies:** Manage Subjects, Topics under each subject, and Streams/Categories.
3. **Examination Management (`admin/examinations.py`):**
   - **Scheduling & Policies:** Set duration, pass criteria, start and end windows, and result release policies (`immediate`, `after_exam_end`, `manual`).
   - **Private Exam Enrollment:** Checkbox for `Private Exam (Enrolled Only)`. Expandable student assignment panel allows enrolling or unassigning specific candidate roll numbers.
4. **Student Management (`admin/students.py`):**
   - Full CRUD table with instant search and activation/deactivation toggles.

### C. Student Examination Engine (`student/examination.py`)
- **Server Timer Synchronization:** Streamlit renders a countdown clock computed from the server deadline (`server_deadline - current_utc_time`). The client never computes or overrides the remaining time.
- **Answer Persistence on Click:** Selecting an option triggers an immediate background `PUT /attempts/{id}/answer` request, storing the selection in the database.
- **Page Refresh Resilience:** If a candidate refreshes the browser, Streamlit reloads the session state from the database via `POST /attempts/start`, seamlessly restoring all previously chosen options and review markers without data loss.
- **Question Palette:** Grid navigation showing status indicators:
  - 🟢 Attempted / Saved
  - 🟣 Marked for Review
  - ⚪ Unattempted
- **Secure Question Delivery:** The API strips `correct_option` and `explanation` from delivered questions, preventing browser DevTools inspection.
- **Idempotent Submission:** Clicking Submit confirms the choice, triggers server-side grading, and redirects to the scorecard. Subsequent clicks receive an idempotent "already submitted" response.

---

## 3. UI/UX & Responsive Design

- **Typography & Color Hierarchy:** Professional educational color palette (`#1E3A8A` deep navy, `#2563EB` royal blue, `#10B981` emerald green, `#EF4444` crimson penalty).
- **Visual Status Badges:** Dynamic HTML badges for `PUBLISHED`, `DRAFT`, `ENROLLED ONLY`, `PUBLIC`, `PASSED`, and `FAILED`.
- **Form Validations:** Clear warnings if dates are inverted, options are blank, or questions are missing.
