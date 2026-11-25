# 02. Backend Audit & Security Analysis Report

---

## 1. Complete API Endpoint Inventory

Extracted from live OpenAPI Schema (`/openapi.json`):

| # | Method | Route | Auth Required | Authorized Roles | Tested by Pytest? | Manually Verified? | Current Status |
|---|--------|-------|---------------|------------------|-------------------|--------------------|----------------|
| 1 | `GET` | `/health` | No | Public | ❌ No | ✅ Yes | ✅ Working |
| 2 | `GET` | `/` | No | Public | ❌ No | ✅ Yes | ✅ Working |
| 3 | `POST` | `/api/v1/auth/login` | No | Public | ✅ Yes | ✅ Yes | ✅ Working |
| 4 | `GET` | `/api/v1/auth/me` | Bearer JWT | Any Active User | ✅ Yes | ✅ Yes | ✅ Working |
| 5 | `POST` | `/api/v1/students/` | Bearer JWT | Admin Only | ✅ Yes | ✅ Yes | ✅ Working |
| 6 | `GET` | `/api/v1/students/` | Bearer JWT | Admin Only | ✅ Yes | ✅ Yes | ✅ Working |
| 7 | `GET` | `/api/v1/students/me` | Bearer JWT | Student Only | ❌ No | ✅ Yes | ⚠️ Needs test |
| 8 | `GET` | `/api/v1/students/{id}` | Bearer JWT | Admin Only | ❌ No | ✅ Yes | ⚠️ Needs test |
| 9 | `PUT` | `/api/v1/students/{id}` | Bearer JWT | Admin Only | ✅ Yes | ✅ Yes | ✅ Working |
| 10 | `DELETE` | `/api/v1/students/{id}` | Bearer JWT | Admin Only | ✅ Yes | ✅ Yes | ✅ Working |
| 11 | `GET` | `/api/v1/categories/` | No | Public | ❌ Direct test | ✅ Yes | ✅ Working |
| 12 | `POST` | `/api/v1/categories/` | Bearer JWT | Admin Only | ✅ In fixture | ✅ Yes | ✅ Working |
| 13 | `GET` | `/api/v1/categories/{id}` | No | Public | ❌ No | ✅ Yes | ⚠️ Needs test |
| 14 | `PUT` | `/api/v1/categories/{id}` | Bearer JWT | Admin Only | ❌ No | ✅ Yes | ⚠️ Needs test |
| 15 | `DELETE` | `/api/v1/categories/{id}` | Bearer JWT | Admin Only | ❌ No | ✅ Yes | ⚠️ Needs test |
| 16 | `GET` | `/api/v1/subjects/` | No | Public | ❌ Direct test | ✅ Yes | ✅ Working |
| 17 | `POST` | `/api/v1/subjects/` | Bearer JWT | Admin Only | ✅ In fixture | ✅ Yes | ✅ Working |
| 18 | `GET` | `/api/v1/subjects/{id}` | No | Public | ❌ No | ✅ Yes | ⚠️ Needs test |
| 19 | `PUT` | `/api/v1/subjects/{id}` | Bearer JWT | Admin Only | ❌ No | ✅ Yes | ⚠️ Needs test |
| 20 | `DELETE` | `/api/v1/subjects/{id}` | Bearer JWT | Admin Only | ❌ No | ✅ Yes | ⚠️ Needs test |
| 21 | `POST` | `/api/v1/questions/` | Bearer JWT | Admin Only | ✅ Yes | ✅ Yes | ✅ Working |
| 22 | `GET` | `/api/v1/questions/` | Bearer JWT | Admin Only | ✅ Yes | ✅ Yes | ✅ Working |
| 23 | `GET` | `/api/v1/questions/{id}` | Bearer JWT | Admin Only | ❌ Direct test | ✅ Yes | ⚠️ Needs test |
| 24 | `PUT` | `/api/v1/questions/{id}` | Bearer JWT | Admin Only | ❌ No | ✅ Yes | ⚠️ Needs test |
| 25 | `DELETE` | `/api/v1/questions/{id}` | Bearer JWT | Admin Only | ❌ Direct test | ✅ Yes | ⚠️ Needs test |
| 26 | `POST` | `/api/v1/questions/import-online` | Bearer JWT | Admin Only | ❌ Unit test | ✅ Yes | ✅ Working |
| 27 | `POST` | `/api/v1/examinations/` | Bearer JWT | Admin Only | ✅ Yes | ✅ Yes | ✅ Working |
| 28 | `GET` | `/api/v1/examinations/` | Bearer JWT | Admin Only | ❌ No | ✅ Yes | ⚠️ Needs test |
| 29 | `GET` | `/api/v1/examinations/available` | Bearer JWT | Student Only | ✅ Yes | ✅ Yes | ✅ Working |
| 30 | `GET` | `/api/v1/examinations/{id}` | Bearer JWT | Admin Only | ❌ No | ✅ Yes | ⚠️ Needs test |
| 31 | `PUT` | `/api/v1/examinations/{id}` | Bearer JWT | Admin Only | ❌ No | ✅ Yes | ⚠️ Needs test |
| 32 | `DELETE` | `/api/v1/examinations/{id}` | Bearer JWT | Admin Only | ❌ No | ✅ Yes | ⚠️ Needs test |
| 33 | `POST` | `/api/v1/examinations/{id}/publish` | Bearer JWT | Admin Only | ✅ Yes | ✅ Yes | ✅ Working |
| 34 | `POST` | `/api/v1/attempts/start` | Bearer JWT | Student Only | ✅ Yes | ✅ Yes | ✅ Working |
| 35 | `PUT` | `/api/v1/attempts/{id}/answer` | Bearer JWT | Student Only | ✅ Yes | ✅ Yes | ✅ Working |
| 36 | `POST` | `/api/v1/attempts/{id}/submit` | Bearer JWT | Student Only | ✅ Yes | ✅ Yes | ✅ Working |
| 37 | `GET` | `/api/v1/attempts/{id}/status` | Bearer JWT | Student Only | ✅ Yes | ✅ Yes | ✅ Working |
| 38 | `GET` | `/api/v1/results/my` | Bearer JWT | Student Only | ❌ Direct test | ✅ Yes | ⚠️ Needs test |
| 39 | `GET` | `/api/v1/results/admin/dashboard-stats` | Bearer JWT | Admin Only | ❌ Direct test | ✅ Yes | ⚠️ Needs test |
| 40 | `GET` | `/api/v1/results/exam/{id}/summary` | Bearer JWT | Admin Only | ❌ Direct test | ✅ Yes | ⚠️ Needs test |
| 41 | `GET` | `/api/v1/results/{id}` | Bearer JWT | Owner or Admin | ✅ Yes | ✅ Yes | ✅ Working |

---

## 2. Security and Code Quality Audit Checklist

### 2.1 Cryptography & Tokens
- [x] **Password Hashing:** Passlib with Bcrypt algorithm used across all user creations.
- [ ] 🔒 **SECRET_KEY Default:** `config.py` contains a default secret string. **Action:** Enforce that in non-debug / production mode (`DEBUG=False`), the server raises an error if `SECRET_KEY` is not provided via environment variable.
- [x] **Algorithm Pinned:** `HS256` explicitly pinned in encoding and decoding calls.
- [x] **Account Deactivation Invalidation:** `get_current_user` queries database dynamically and checks `user.is_active`. Deactivating a student immediately revokes their API access even if their JWT has not expired.
- [ ] ⚠️ **Rate Limiting:** `/api/v1/auth/login` currently has no IP/username rate limiter. **Action:** Implement in-memory rate limiter on login attempts to guard against brute-force attacks.

### 2.2 Authorization & Access Control
- [x] **Administrative Endpoint Protection:** Enforced via `Depends(require_admin)`.
- [x] **Student Data Isolation:** Students can only fetch their own profile, attempts, and results. Querying another student's result ID yields `403 Forbidden`.
- [x] **Question Answer Masking:** `QuestionStudentResponse` omits `correct_option` and `explanation`.
- [x] **Result Release Policy:** Results respect exam `result_release_policy` (`immediate`, `after_exam_end`, `manual`).

### 2.3 Timing & State Integrity
- [x] **Server-Authoritative Timer:** Server computes deadline:
  $$\text{server\_deadline} = \min(\text{started\_at} + \text{duration}, \text{exam.end\_time})$$
- [x] **UTC Normalization:** All comparisons use `datetime.now(timezone.utc)`.
- [ ] ⚠️ **Expired Session Auto-Sweep:** Currently, an expired attempt is finalized when the student (or an endpoint) queries it. If a student closes their browser and never returns, the attempt remains in `in_progress` until accessed. **Action:** Implement an automatic expired attempt sweep service/endpoint.

### 2.4 Integrity & Mutation Guards
- [ ] ⚠️ **Question Deletion Protection:** If a question has already been used in an examination with attempts, editing its text or marks can corrupt historical records. **Action:** Enforce strict snapshotting / mutation guards preventing deletion or core text edits of questions linked to completed attempts.
- [ ] ⚠️ **Exam Assignment / Target Audience:** Currently, all published exams are visible to all students. **Action:** Implement `exam_assignments` so exams can be assigned to specific student rosters.
