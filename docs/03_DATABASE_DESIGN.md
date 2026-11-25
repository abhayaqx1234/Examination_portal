# 03 — DATABASE DESIGN & SCHEMA ARCHITECTURE

**Project:** Online Examination Portal with Question Bank Management  
**Engine:** PostgreSQL (Production) / SQLite 3 (Local Development & Fallback)  
**ORM:** SQLAlchemy 2.0  
**Migration Tool:** Alembic  
**Current Alembic Head:** `400fa39c2377`

---

## 1. Schema Overview

The database contains **13 relational tables** with strict foreign keys, cascading deletion rules, unique constraints, and optimized indexes.

| Table Name | Primary Purpose | Foreign Key References | Unique Constraints |
|---|---|---|---|
| `users` | Base authentication table for all identities | None | `username`, `email` |
| `students` | Extended academic profile for candidates | `users.id` (1-to-1) | `student_id`, `user_id` |
| `categories` | High-level stream grouping (e.g., GATE, JEE, NEET) | None | `name` |
| `subjects` | Academic subjects (e.g., OS, DBMS, Physics) | `categories.id` | `code` |
| `topics` | Hierarchical sub-topic under a subject | `subjects.id` | None |
| `questions` | Multiple-choice questions bank | `subjects.id`, `topics.id`, `categories.id`, `users.id` | None |
| `examinations` | Test configurations, schedule windows, policies | `categories.id`, `subjects.id`, `users.id` | `code` |
| `examination_questions` | Many-to-many junction between exam and questions | `examinations.id`, `questions.id` | None |
| `exam_assignments` | Student-to-private-exam enrollment | `examinations.id`, `students.id` | `(examination_id, student_id)` |
| `examination_attempts` | Candidate test attempt sessions with server timers | `examinations.id`, `students.id` | None |
| `student_answers` | Saved candidate options per question | `examination_attempts.id`, `questions.id` | None |
| `results` | Automatically calculated scores and performance | `examination_attempts.id`, `students.id`, `examinations.id` | `attempt_id` |
| `audit_logs` | Immutable security audit trail | `users.id` | None |

---

## 2. Entity-Relationship Diagram (Mermaid)

```mermaid
erDiagram
    users ||--o| students : "1-to-1 profile"
    users ||--o{ questions : "created_by"
    users ||--o{ examinations : "created_by"
    users ||--o{ audit_logs : "performed_by"

    categories ||--o{ subjects : "contains"
    categories ||--o{ questions : "categorizes"
    categories ||--o{ examinations : "classifies"

    subjects ||--o{ topics : "contains"
    subjects ||--o{ questions : "belongs_to"
    subjects ||--o{ examinations : "focuses_on"

    topics ||--o{ questions : "refines"

    examinations ||--o{ examination_questions : "includes"
    questions ||--o{ examination_questions : "assigned_to"

    examinations ||--o{ exam_assignments : "restricts_to"
    students ||--o{ exam_assignments : "enrolled_in"

    examinations ||--o{ examination_attempts : "attempted_in"
    students ||--o{ examination_attempts : "attempts"

    examination_attempts ||--o{ student_answers : "records"
    questions ||--o{ student_answers : "answers"

    examination_attempts ||--|| results : "produces"
    students ||--o{ results : "earns"
    examinations ||--o{ results : "evaluates"

    users {
        int id PK
        string username UK
        string email UK
        string hashed_password
        string role
        boolean is_active
        datetime created_at
    }

    students {
        int id PK
        int user_id FK,UK
        string student_id UK
        string full_name
        string phone
        string department
        datetime created_at
    }

    categories {
        int id PK
        string name UK
        string description
    }

    subjects {
        int id PK
        string name
        string code UK
        int category_id FK
        string description
    }

    topics {
        int id PK
        int subject_id FK
        string name
        string code
        string description
        datetime created_at
    }

    questions {
        int id PK
        int subject_id FK
        int topic_id FK
        int category_id FK
        text question_text
        text option_a
        text option_b
        text option_c
        text option_d
        string correct_option
        text explanation
        float marks
        float negative_marks
        string difficulty
        boolean is_active
        int created_by FK
        datetime created_at
    }

    examinations {
        int id PK
        string title
        string code UK
        text description
        int category_id FK
        int subject_id FK
        int duration_minutes
        float total_marks
        float pass_percentage
        datetime start_time
        datetime end_time
        boolean is_active
        boolean is_published
        boolean is_assigned_only
        boolean shuffle_questions
        string result_release_policy
        int created_by FK
    }

    examination_questions {
        int id PK
        int examination_id FK
        int question_id FK
        float marks
        float negative_marks
        int question_order
    }

    exam_assignments {
        int id PK
        int examination_id FK
        int student_id FK
        datetime assigned_at
    }

    examination_attempts {
        int id PK
        int examination_id FK
        int student_id FK
        datetime started_at
        datetime submitted_at
        datetime server_deadline
        string status
        string ip_address
    }

    student_answers {
        int id PK
        int attempt_id FK
        int question_id FK
        string selected_option
        boolean is_marked_for_review
        datetime answered_at
    }

    results {
        int id PK
        int attempt_id FK,UK
        int student_id FK
        int examination_id FK
        int total_questions
        int attempted_questions
        int correct_answers
        int incorrect_answers
        int unattempted_questions
        float total_marks
        float obtained_marks
        float percentage
        boolean is_passed
        datetime evaluated_at
    }

    audit_logs {
        int id PK
        int user_id FK
        string action
        string target_type
        int target_id
        text details
        string ip_address
        datetime created_at
    }
```

---

## 3. Schema Gap Analysis (Before vs. After)

| Component | Initial State | Deficiencies Identified | Implemented Enhancement |
|---|---|---|---|
| **Topic Hierarchy** | None (Subjects only) | Questions could only be grouped coarsely by subject; competitive exams require granular topic mapping (e.g. OS -> Deadlocks). | Created `topics` table under `subjects.id` (1-to-many), linked `questions.topic_id` with `ondelete='SET NULL'`. |
| **Candidate Assignment** | All published exams visible to all students | Inability to host private tests, scholarship screenings, or make-up exams for designated students. | Added `examinations.is_assigned_only` flag and `exam_assignments` join table with unique constraint `(examination_id, student_id)`. |
| **Security Audit Trail** | Console logging only | No persistent record of administrative actions, login failures, or test submissions. | Created `audit_logs` table recording user, action, target entity, IP address, and timestamp. |
| **Question Deletion Safety** | Question deletion caused cascading anomalies | Deleting a question previously attempted by students would corrupt score calculations. | Enforced protection: deleting or altering options/marks on questions in attempted exams is blocked with HTTP 400. |
| **Attempt Finalization** | Handled only upon manual submit | Candidates who closed their browser tab without submitting had attempts stuck in `in_progress`. | Added `sweep_expired_attempts(db)` which auto-finalizes expired attempts to `timed_out` on backend boot and via API. |
| **Rate Limiting** | Unlimited login attempts | Susceptible to brute-force credential stuffing. | Implemented sliding-window `InMemoryRateLimiter` on `/auth/login` returning HTTP 429 after 10 attempts/min. |

---

## 4. Indexing & Optimization Strategy

1. **Foreign Key Indexes:**
   - All foreign keys (`student_id`, `examination_id`, `subject_id`, `topic_id`, `attempt_id`) are indexed to optimize relational joins.
2. **Search Indexes:**
   - `questions.question_text` and `examinations.code` are indexed for fast searching.
   - `audit_logs.action` and `audit_logs.created_at` are indexed for chronologically ordered security queries.
3. **Dual Dialect Support:**
   - Production PostgreSQL uses native pooling and SSL parameters (`sslmode=require`).
   - Development SQLite uses absolute path resolution (`Path(__file__).parent.parent / "minor.db"`) with named constraint batch alterations for Alembic.
