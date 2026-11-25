# 🎓 ApexExam — Online Examination Portal with Question Bank Management

A production-grade, secure, and deployable web-based Online Examination Portal featuring automated evaluation, question bank taxonomy management, server-authoritative timer synchronization, and intuitive role-based portals for Administrators and Students.

Developed with **FastAPI**, **SQLAlchemy**, **Alembic**, **PostgreSQL** (with zero-config SQLite development fallback), and **Streamlit** with **Plotly** analytics.

---

## 📑 Table of Contents
1. [Project Overview](#-project-overview)
2. [Technology Stack](#-technology-stack)
3. [Architecture & System Flow](#-architecture--system-flow)
4. [Directory Structure](#-directory-structure)
5. [Local Setup & Installation](#-local-setup--installation)
6. [Database Setup & Migrations](#-database-setup--migrations)
7. [Running the Application](#-running-the-application)
8. [Default Demo Credentials](#-default-demo-credentials)
9. [Automated Testing Suite](#-automated-testing-suite)
10. [REST API Documentation](#-rest-api-documentation)
11. [Online Deployment Guide](#-online-deployment-guide)
    - [Neon PostgreSQL Database](#1-database-neon-serverless-postgres)
    - [FastAPI Backend on Render](#2-backend-render-web-service)
    - [Streamlit Frontend on Community Cloud](#3-frontend-streamlit-community-cloud)
12. [College Minor Project Demonstration Checklist](#-college-minor-project-demonstration-checklist)

---

## 🌟 Project Overview

**ApexExam** bridges the gap between academic examination administration and seamless candidate testing:

- **For Administrators:** Centralized Question Bank with difficulty tagging, subject/category classification, positive and negative marking, exam scheduling with duration controls, question shuffling, and rich Plotly analytics covering pass/fail ratios and score distributions.
- **For Students:** Clean, distraction-free test interface with real-time countdown timer synchronized with the server, persistent auto-saving of answers, Question Palette with status indicators (Green: Answered, Red: Unanswered, Purple: Marked for Review, Grey: Not Visited), and instant scorecard evaluation with solutions.
- **Security & Integrity:** Server-side evaluation, server-authoritative time deadlines, bcrypt password hashing, signed JWT Bearer tokens, and role-based access control preventing unauthorized data leakage.

---

## 🛠️ Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend API** | Python 3.11, FastAPI, Pydantic v2, Uvicorn |
| **ORM & Database** | SQLAlchemy 2.0, Alembic, PostgreSQL (`psycopg2-binary`), SQLite fallback |
| **Authentication** | OAuth2 Bearer, PyJWT, Passlib with Bcrypt |
| **Frontend UI** | Streamlit, Streamlit Components, Custom CSS |
| **Analytics & Data** | Plotly Express, Plotly Graph Objects, Pandas |
| **HTTP Transport** | HTTPX |
| **Testing** | Pytest, Pytest-Cov, FastAPI TestClient |
| **Production Hosting** | Neon (PostgreSQL), Render (FastAPI Web Service), Streamlit Community Cloud |

---

## 🏛️ Architecture & System Flow

```
                      ┌──────────────────────────────────────────────┐
                      │          Streamlit Community Cloud           │
                      │  (Admin Portal / Student Exam Interface)     │
                      └──────────────────────┬───────────────────────┘
                                             │ HTTP Requests (HTTPX)
                                             │ Bearer JWT Authentication
                                             ▼
                      ┌──────────────────────────────────────────────┐
                      │              Render Web Service              │
                      │         (FastAPI / Uvicorn Server)           │
                      │  - Role-based dependencies (Admin / Student) │
                      │  - Server-authoritative timer deadline       │
                      │  - Automated grading & negative marks        │
                      └──────────────────────┬───────────────────────┘
                                             │ Connection Pool (SSL)
                                             ▼
                      ┌──────────────────────────────────────────────┐
                      │          Neon Serverless PostgreSQL          │
                      │             (or SQLite for Local)            │
                      │  - Users, Students, Categories, Subjects     │
                      │  - Questions, Examinations, ExamQuestions    │
                      │  - ExaminationAttempts, Answers, Results     │
                      └──────────────────────────────────────────────┘
```

---

## 📁 Directory Structure

```
Minor/
├── backend/
│   ├── alembic/                 # Database migration scripts
│   │   ├── versions/            # Versioned migration revisions
│   │   └── env.py               # Alembic runner configuration
│   ├── app/
│   │   ├── config.py            # Pydantic BaseSettings (.env loading, security checks)
│   │   ├── database.py          # SQLAlchemy engine, naming conventions, sessionmaker, get_db
│   │   ├── main.py              # FastAPI app instance, CORS, routers, lifespan hooks
│   │   ├── dependencies/        # FastAPI dependencies (auth, database)
│   │   ├── models/              # SQLAlchemy 2.0 models (13 entities: users, students, categories, subjects, topics, questions, examinations, exam_questions, exam_assignments, attempts, answers, results, audit_logs)
│   │   ├── schemas/             # Pydantic request/response schemas
│   │   ├── services/            # Core business logic (grading, engine, students, topics, audit)
│   │   ├── routers/             # API v1 routes (auth, questions, exams, attempts, topics, audit...)
│   │   └── utils/               # Rate limiter, security, Bcrypt, admin & demo data seeders
│   ├── tests/                   # Pytest automated test suite (22 unit & E2E tests)
│   ├── alembic.ini              # Alembic config
│   ├── requirements.txt         # Backend Python dependencies
│   └── .env.example             # Template for backend secrets
│
├── frontend/
│   ├── admin/                   # Admin UI (dashboard, students, question bank with topics & importer, exams with enrollments, results)
│   ├── student/                 # Student UI (dashboard, catalog, live exam engine, scorecards)
│   ├── api/                     # HTTPX API client wrappers communicating with FastAPI
│   ├── components/              # Reusable UI widgets, headers, and CSS stylesheets
│   ├── .streamlit/              # Streamlit theme & secrets configuration
│   ├── app.py                   # Main Streamlit application entry point
│   ├── config.py                # Frontend configuration & API base URL
│   ├── requirements.txt         # Frontend Python dependencies
│   └── .env.example             # Frontend environment template
│
├── docs/                        # Complete Engineering & Audit Documentation Dossier
│   ├── 01_README_CLAIMS_VERIFICATION.md
│   ├── 02_BACKEND_AUDIT.md
│   ├── 03_DATABASE_DESIGN.md
│   ├── 04_FRONTEND_AUDIT.md
│   ├── 05_DEPLOYMENT_REVIEW.md
│   ├── 06_E2E_REPORT.md
│   └── 07_FINAL_STATUS_REPORT.md
│
├── CHANGELOG_AUDIT.md           # Granular audit log of all files modified/created
├── render.yaml                  # Render deployment blueprint (Backend + Frontend)
├── .gitignore                   # Version control ignore rules
└── README.md                    # Project documentation
```

---

## 💻 Local Setup & Installation

### Prerequisites
- Python 3.10+ (Recommended Python 3.11)
- Git

### 1. Clone or Open Project Directory
```bash
cd Minor
```

### 2. Backend Dependencies Installation
```bash
cd backend
pip install -r requirements.txt
```

### 3. Frontend Dependencies Installation
```bash
cd ../frontend
pip install -r requirements.txt
cd ..
```

---

## 🗄️ Database Setup & Migrations

The portal is equipped with an **intelligent dual-dialect engine**:
- If `DATABASE_URL` is set in `backend/.env`, it connects to PostgreSQL.
- If `DATABASE_URL` is unset, it automatically initializes and runs on local SQLite (`backend/minor.db`).

### Apply Migrations
```bash
cd backend
python -m alembic upgrade head
```

### Seed Default Administrator & Demo Data
Run the built-in seeders to populate rich examination content, questions, and demo accounts:
```bash
# Seed initial administrator:
python -m app.utils.seed_admin

# Seed comprehensive demo curriculum (subjects, questions, exams, students):
python -m app.utils.seed_demo_data
```

---

## 🚀 Running the Application

### Step 1: Start the FastAPI Backend Server
In your first terminal:
```bash
cd backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
- Interactive Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc Documentation: `http://127.0.0.1:8000/redoc`
- Health Endpoint: `http://127.0.0.1:8000/health`

### Step 2: Start the Streamlit Frontend App
In a second terminal:
```bash
cd frontend
streamlit run app.py
```
The application will launch in your browser at:
`http://localhost:8501`

---

## 🔑 Default Demo Credentials

| Role | Username | Password | Notes |
| :--- | :--- | :--- | :--- |
| **Administrator** | `admin` | `Admin@12345` | Full access to question bank, student management, exams, audit logs, and results |
| **Student 1** | `student1` | `Student@123` | Roll No: `CS-2026-001`, Alex Turner (Enrolled in Private Exam & Closed Exam Result) |
| **Student 2** | `student2` | `Student@123` | Roll No: `CS-2026-002`, Sarah Connor (Enrolled in Private Exam) |
| **Student 3** | `student3` | `Student@123` | Roll No: `EC-2026-003`, Rahul Sharma |
| **Student 4** | `student4` | `Student@123` | Roll No: `EE-2026-004`, Priya Patel |
| **Student 5** | `student5` | `Student@123` | Roll No: `ME-2026-005`, Amit Verma |

*(Administrators can register unlimited new students directly inside the Admin portal).*

---

## 🧪 Automated Testing Suite

The backend contains automated tests covering authentication, question bank management, exam scheduling, attempt lifecycle, answer persistence, deadline expiration, automated scoring arithmetic, rate limiting, and the complete 14-step E2E portal lifecycle.

To run the complete test suite:
```bash
cd backend
python -m pytest -v --cov=app
```

Output:
```
tests/test_auth.py::test_login_success PASSED
tests/test_auth.py::test_login_invalid_password PASSED
tests/test_auth.py::test_login_nonexistent_user PASSED
tests/test_auth.py::test_get_me_endpoint PASSED
tests/test_auth.py::test_get_me_unauthorized PASSED
tests/test_auth.py::test_student_cannot_access_admin_endpoints PASSED
tests/test_core_enhancements.py::test_topic_crud_and_question_association PASSED
tests/test_core_enhancements.py::test_private_exam_assignment_flow PASSED
tests/test_core_enhancements.py::test_audit_log_generation PASSED
tests/test_e2e_flow.py::test_complete_14_step_e2e_portal_flow PASSED
tests/test_exam_engine_and_results.py::test_student_available_exams PASSED
tests/test_exam_engine_and_results.py::test_exam_attempt_lifecycle_and_evaluation PASSED
tests/test_examinations.py::test_create_examination PASSED
tests/test_examinations.py::test_invalid_exam_times_rejected PASSED
tests/test_examinations.py::test_publish_examination PASSED
tests/test_questions.py::test_create_and_get_question PASSED
tests/test_questions.py::test_filter_questions PASSED
tests/test_students.py::test_create_student_success PASSED
tests/test_students.py::test_create_duplicate_student_id_fails PASSED
tests/test_students.py::test_search_and_list_students PASSED
tests/test_students.py::test_update_student PASSED
tests/test_students.py::test_deactivate_student PASSED
======================== 22 passed, 1 warning in 8.52s (69% Coverage) ========================
```

---

## 📡 REST API Documentation

Key endpoints available under `/api/v1`:

### Authentication & Identification
- `POST /api/v1/auth/login` — Authenticate and receive JWT Bearer token
- `GET /api/v1/auth/me` — Retrieve current authenticated user profile

### Student Management (Admin)
- `POST /api/v1/students/` — Register new candidate
- `GET /api/v1/students/` — Search & list candidates with pagination
- `GET /api/v1/students/{id}` — Candidate details
- `PUT /api/v1/students/{id}` — Update candidate profile
- `DELETE /api/v1/students/{id}` — Deactivate or delete candidate

### Question Bank & Taxonomies
- `GET/POST /api/v1/categories/` — Manage exam categories
- `GET/POST /api/v1/subjects/` — Manage academic subjects
- `GET /api/v1/questions/` — Filter questions (by subject, difficulty, keyword)
- `POST /api/v1/questions/` — Create multiple choice question
- `PUT /api/v1/questions/{id}` — Update question statement/options
- `DELETE /api/v1/questions/{id}` — Remove or deactivate question

### Examination Management
- `POST /api/v1/examinations/` — Create exam and link questions
- `GET /api/v1/examinations/` — Administrator exam roster
- `GET /api/v1/examinations/available` — Active published exams for student
- `POST /api/v1/examinations/{id}/publish` — Validate & publish exam

### Examination Engine & Grading
- `POST /api/v1/attempts/start` — Start new attempt or resume session
- `PUT /api/v1/attempts/{id}/answer` — Autosave candidate answer
- `POST /api/v1/attempts/{id}/submit` — Idempotent submission & auto-grading
- `GET /api/v1/attempts/{id}/status` — Real-time server timer synchronization

### Results & Analytics
- `GET /api/v1/results/my` — Candidate historical scorecards
- `GET /api/v1/results/{id}` — Detailed question-by-question solution breakdown
- `GET /api/v1/results/exam/{id}/summary` — Comprehensive exam analytics for Admin
- `GET /api/v1/results/admin/dashboard-stats` — Global portal KPIs

---

## ☁️ Online Deployment Guide

### 1. Database: Neon Serverless Postgres
1. Sign up for free at [neon.tech](https://neon.tech).
2. Create a new project (e.g., `exam-portal-db`).
3. Copy your Connection String:
   `postgresql://neondb_owner:password@ep-cool-fog-123456.us-east-2.aws.neon.tech/neondb?sslmode=require`

### 2. Backend: Render Web Service
1. Sign up at [render.com](https://render.com) and click **New + > Web Service**.
2. Connect your Git repository.
3. Configure settings:
   - **Root Directory:** `backend`
   - **Environment:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt && alembic upgrade head && python -m app.utils.seed_demo_data`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 4`
4. Add Environment Variables:
   - `DATABASE_URL`: *(Your Neon PostgreSQL connection string)*
   - `SECRET_KEY`: *(A strong secret string)*
   - `ALLOWED_ORIGINS`: `*` *(or your Streamlit Cloud URL)*
5. Deploy service and copy your public backend URL (e.g., `https://exam-portal-api.onrender.com`).

### 3. Frontend: Streamlit Community Cloud
1. Sign up at [share.streamlit.io](https://share.streamlit.io).
2. Click **New app**, select your repository and branch.
3. Settings:
   - **Main file path:** `frontend/app.py`
4. In **Advanced settings > Secrets**, configure:
   ```toml
   API_BASE_URL = "https://exam-portal-api.onrender.com/api/v1"
   ```
5. Click **Deploy!** Your portal will be accessible worldwide via its public URL.

---

## 🎓 College Minor Project Demonstration Checklist

When presenting this project to your college evaluators:

1. **Architecture Explanation:** Highlight the clean separation of concerns — FastAPI handles strict business logic, server-authoritative timers, and automatic evaluation, while Streamlit delivers a responsive SaaS UI communicating via HTTPX.
2. **Admin Demonstration:**
   - Log in as `admin`.
   - Show the **Dashboard** with Plotly metrics.
   - Go to **Student Management** and enroll a candidate in real time.
   - Go to **Question Bank**, filter by difficulty, and add a question with positive and negative marking.
   - Go to **Examinations** and create a scheduled examination, linking questions from the bank.
3. **Student Demonstration:**
   - Log in in an incognito window as `student1`.
   - Show the **Available Examinations** catalog.
   - Click **Start Examination**.
   - Show the live **Countdown Timer** and explain that it is governed by the server deadline, preventing client-side tampering.
   - Select options and show how answers auto-save to the database immediately without page loss on refresh.
   - Demonstrate the **Question Palette** colors (Green for answered, Purple for marked for review, Red for unanswered).
   - Click **Submit Examination**.
4. **Grading & Results Demonstration:**
   - Immediately show the auto-calculated result showing total marks, negative penalty calculations, percentage, and pass/fail verdict.
   - Show the detailed question breakdown with correct answers and explanations.
   - Return to the Admin portal and show how the **Results Analytics** immediately updates with the candidate's submission.
