# Audit & Completion Changelog

This document logs every modified or created file, the reason for the change, and the verification status.

## [Completion & Verification Session] - 2026-11-25

### Database Models & Migrations
- `backend/app/models/topic.py`: Created model for academic topics under subjects.
- `backend/app/models/assignment.py`: Created model for student-to-private-exam enrollment (`ExamAssignment`).
- `backend/app/models/audit_log.py`: Created model for immutable security audit trail (`AuditLog`).
- `backend/app/models/examination.py`: Added `is_assigned_only` boolean with `server_default=text('0')` and relationships for assignments.
- `backend/app/models/question.py`: Added `topic_id` foreign key reference with `ondelete='SET NULL'`.
- `backend/app/models/subject.py`: Added `topics` relationship.
- `backend/app/models/student.py`: Added `assignments` relationship.
- `backend/app/models/__init__.py`: Registered `Topic`, `ExamAssignment`, and `AuditLog`.
- `backend/app/database.py`: Added `MetaData` naming convention dictionary for cross-dialect constraint naming.
- `backend/alembic/versions/400fa39c2377_add_topics_exam_assignments_and_audit_.py`: Generated and executed Alembic migration.

### Backend Services & Routers
- `backend/app/schemas/topic.py`: Created `TopicBase`, `TopicCreate`, `TopicUpdate`, `TopicResponse`.
- `backend/app/schemas/assignment.py`: Created `ExamAssignRequest`, `ExamAssignmentResponse`.
- `backend/app/schemas/question.py`: Added `topic_id` and `topic_name` support.
- `backend/app/schemas/examination.py`: Added `is_assigned_only` flag.
- `backend/app/services/topic_service.py`: Implemented Topic CRUD logic.
- `backend/app/services/audit_service.py`: Implemented `log_audit` and `get_audit_logs`.
- `backend/app/utils/rate_limiter.py`: Implemented thread-safe sliding-window `InMemoryRateLimiter`.
- `backend/app/routers/topics.py`: Created REST endpoints for topic management.
- `backend/app/routers/audit.py`: Created admin endpoint for audit log inspection.
- `backend/app/routers/auth.py`: Integrated rate limiting and audit logging on `/auth/login`.
- `backend/app/services/question_service.py`: Added topic filtering and attempt protection checks (blocks altering or deleting questions in attempted exams).
- `backend/app/routers/questions.py`: Added `topic_id` filter parameter.
- `backend/app/services/exam_service.py`: Added `is_assigned_only` filtering for students, and assignment enrollment helper methods.
- `backend/app/routers/examinations.py`: Added endpoints for assigning and unassigning students to exams.
- `backend/app/services/attempt_service.py`: Added `is_assigned_only` access validation and `sweep_expired_attempts(db)`.
- `backend/app/routers/attempts.py`: Added `POST /attempts/sweep-expired` endpoint.
- `backend/app/main.py`: Registered `topics` and `audit` routers, added expired attempt sweep on startup.

### Demo Data & Deployment
- `backend/app/utils/seed_demo_data.py`: Expanded seed data to 151 questions across 7 categories, 12 subjects, and 21 topics (GATE CSE, JEE Main, NEET, UPSC, Campus Placement), 4 distinct examinations (Live, Future, Closed with Result, Private), and 5 students. Verified 100% idempotent.
- `backend/app/config.py`: Added `ENVIRONMENT` setting and security warning for default secret keys in production.
- `render.yaml`: Updated deployment pipeline for Render backend and frontend services.
- `frontend/.env.example`: Created sample configuration.

### Frontend UI
- `frontend/api/questions.py`: Added `get_topics`, `create_topic`, `delete_topic`, and updated `get_questions` with `topic_id`.
- `frontend/api/exams.py`: Added `assign_students_to_exam`, `get_exam_assignments`, `unassign_student_from_exam`.
- `frontend/admin/question_bank.py`: Added topic selection on question creation, topic filtering in browse tab, and topic management in taxonomies tab.
- `frontend/admin/examinations.py`: Added private exam checkbox and candidate enrollment management interface.

### Testing & Documentation
- `backend/tests/test_core_enhancements.py`: Tested Topic CRUD, private exam assignments, and audit logging.
- `backend/tests/test_e2e_flow.py`: Implemented comprehensive 14-step end-to-end automated lifecycle test (100% passed).
- `docs/01_README_CLAIMS_VERIFICATION.md`: Verified all 18 claims from README against live execution.
- `docs/02_BACKEND_AUDIT.md`: Detailed audit of endpoints, models, schemas, and security.
- `docs/03_DATABASE_DESIGN.md`: Detailed schema documentation with Mermaid ER diagram and gap analysis.
- `docs/04_FRONTEND_AUDIT.md`: Complete frontend inventory, state management, and resilience audit.
- `docs/05_DEPLOYMENT_REVIEW.md`: Cloud infrastructure guide, environment matrix, and cold start mitigations.
- `docs/06_E2E_REPORT.md`: Step-by-step test execution log of the 14-step automated lifecycle.
- `docs/07_FINAL_STATUS_REPORT.md`: Completion scorecard, 15 Viva Voce Q&A defense answers, 10-minute demo script, and layman explanation.
