# 🛠️ FIX REQUEST: "Give Exam" button does nothing for students
 
**Project:** Designing of Online Examination Portal with Question Bank of Different Examinations (ApexExam)
**Repo:** `E:\Minor`
**Stack:** FastAPI + SQLAlchemy backend (`backend/`), Streamlit frontend (`frontend/`)
**Reference:** see `done.md` for the full architecture (13 tables, endpoints, seed data, demo credentials)
 
---
 
## 1. The Problem
 
When I log in as a **student** (e.g. `student1` / `Student@123`) and click **"Give Exam"** (or Start / Attempt) on an exam card, **nothing happens**.
 
- No exam page opens.
- No questions are shown.
- No visible error message.
## 2. Expected Behaviour
 
1. Student logs in and sees the list of available exams (live, published, not expired, and either public or assigned to them).
2. Student clicks **Give Exam / Start Exam** on an exam card.
3. The frontend calls `POST /attempts/start` for that exam.
4. The backend creates (or resumes) an attempt and returns the questions (without `correct_option` / `explanation`), plus `server_deadline`.
5. The UI **immediately switches to the exam-taking screen** showing:
   - Exam title, countdown timer (based on `server_deadline`)
   - One question at a time (or paginated), with options A–D as radio buttons
   - Question palette / navigator (answered, unanswered, marked for review)
   - Previous / Next / Mark for Review / Clear Response buttons
   - Submit Exam button with confirmation
6. Selecting an option immediately saves via `PUT /attempts/{attempt_id}/answer`.
7. Refreshing the browser must resume the same attempt with saved answers (idempotent start).
8. On submit or timeout, the result is calculated and shown (according to `result_release_policy`).
---
 
## 3. Likely Root Causes (investigate in this order)
 
### A. Streamlit button / rerun problem (most likely)
`st.button()` returns `True` only for **one** script run. If the code does this:
 
```python
if st.button("Give Exam"):
    data = start_attempt(exam_id)
    render_exam(data)      # ❌ disappears on next rerun
```
 
the exam UI vanishes on the very next rerun (any widget click), or the click never navigates anywhere.
 
**Fix pattern:** store state in `st.session_state` and call `st.rerun()`:
 
```python
if st.button("Give Exam", key=f"start_{exam['id']}"):
    resp = api.start_attempt(exam["id"])
    if resp.ok:
        st.session_state["active_attempt"] = resp.json()   # attempt_id, questions, server_deadline
        st.session_state["current_q_index"] = 0
        st.session_state["page"] = "take_exam"
        st.rerun()
    else:
        st.error(f"Could not start exam: {resp.status_code} - {resp.text}")
```
 
And in the main router (`frontend/app.py`), make sure `page == "take_exam"` renders the exam-taking view **before** the dashboard, whenever `active_attempt` exists in session state.
 
### B. Missing / duplicate widget keys
Several exam cards in a loop with the same button label and **no unique `key=`** cause Streamlit to silently misbehave or raise `DuplicateWidgetID`. Every button must use `key=f"start_exam_{exam_id}"`.
 
### C. Exam-taking page not wired up
Check that the student exam-taking module (e.g. `frontend/student/take_exam.py` or similar) actually exists, is imported in `app.py`, and is reachable from the router/sidebar navigation. If it is missing or never called, create it.
 
### D. API call failing silently
In `frontend/api/` the start-attempt function may swallow exceptions or ignore non-200 responses. It must:
- Send the `Authorization: Bearer <token>` header.
- Call the correct URL (`POST {API_URL}/attempts/start`) with the correct JSON body (verify field name: `examination_id` vs `exam_id`) against the Pydantic schema in `backend/app/schemas/`.
- Show the backend error text in the UI with `st.error(...)`, never fail silently.
### E. Backend rejecting the request
Test directly in Swagger (`http://127.0.0.1:8000/docs`) as `student1`. Check each of these in `attempt_service.start_or_resume_exam`:
- Exam `is_published = True` and `is_active = True`.
- Current time is within `start_time` and `end_time`. **Watch for timezone issues**: naive local datetime vs `datetime.now(timezone.utc)`. Asia/Calcutta (UTC+05:30) vs UTC mismatch can make a live exam look "not started" or "ended". Normalise everything to UTC-aware datetimes, and compare consistently (SQLite returns naive datetimes, so attach `tzinfo=timezone.utc` before comparing).
- `is_assigned_only` check returns 403 for non-enrolled students.
- The exam actually has questions linked in `examination_questions` (an exam with zero questions can return an empty list and render a blank page).
- Student already has a `submitted` / `timed_out` attempt (decide: show "already attempted, view result" instead of failing silently).
### F. Response shape mismatch
The frontend may expect keys (`questions`, `attempt_id`, `server_deadline`, `topic_name`) that differ from what the backend returns. Print the real JSON and align both sides.
 
### G. Seed data
Make sure at least one exam is **Live right now** (start_time in the past, end_time in the future, relative to the current date) and has questions attached. If the seed uses fixed dates, they may have expired; change the seed to compute dates relative to `datetime.now(timezone.utc)` (e.g. start = now − 1 day, end = now + 30 days) so the demo always has a live exam.
 
---
 
## 4. Required Changes (deliverables)
 
1. **Reproduce** the bug first. Log in as `student1`, click the button, and capture the browser result, the Streamlit terminal logs and the FastAPI logs. Report the exact root cause found.
2. **Fix the start flow** so clicking "Give Exam" starts or resumes the attempt and opens the exam screen with questions.
3. **Build or repair the exam-taking UI** (`frontend/student/...`) with:
   - Live countdown timer from `server_deadline` (use `streamlit-autorefresh` or `st.fragment(run_every=1)` if available; otherwise a lightweight JS/HTML countdown that does not rerun the script).
   - Question display, option radio buttons, question navigator palette with colours for answered / unanswered / marked.
   - Auto-save on every answer change (`PUT /attempts/{id}/answer`).
   - Submit with confirmation (`POST /attempts/{id}/submit`), then show a result summary.
   - Auto-submit when the timer reaches zero.
4. **Error handling:** every failure (403 not enrolled, 400 exam not live, network error, expired attempt) must show a clear human-readable message in the UI.
5. **Refresh resilience:** after `F5`, the student returns to the same attempt with the same selected answers (use the idempotent start endpoint to rehydrate session state when `active_attempt` is missing).
6. **Seed fix:** ensure the demo has a currently-live exam with questions, relative to the current date.
7. **Tests:** add or extend a test in `backend/tests/` confirming that `POST /attempts/start` returns a non-empty question list for a live published exam and 403 for an unassigned student on a private exam. Existing 22 tests must still pass:
```bash
cd backend
python -m pytest -v --cov=app
```
8. **Update docs:** add a short note to `CHANGELOG_AUDIT.md` describing the fix.
---
 
## 5. How to Verify (acceptance checklist)
 
- [ ] Start backend: `cd backend && python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload`
- [ ] Start frontend: `cd frontend && python -m streamlit run app.py --server.port 8501`
- [ ] Login as `student1` / `Student@123`.
- [ ] A live exam card is visible on the dashboard.
- [ ] Click **Give Exam**: the exam screen opens immediately and Question 1 is displayed.
- [ ] Timer counts down and matches the server deadline.
- [ ] Select an option, go Next, go back: the selection is preserved.
- [ ] Mark for review / clear response work; the palette colours update.
- [ ] Refresh the browser (F5): same attempt resumes with answers intact.
- [ ] Submit: result summary is shown (score, correct / incorrect / unattempted, percentage, pass / fail), subject to the release policy.
- [ ] Login as `student3` (not enrolled): the private exam is hidden or returns a clear 403 message.
- [ ] Clicking Give Exam on an already-submitted exam shows a clear message, not a blank page.
- [ ] All pytest tests pass.
---
 
## 6. Constraints
 
- Do **not** break existing endpoints, schemas or the 13-table database design.
- Keep Pydantic v2 style (`ConfigDict`, `model_validator`).
- If any DB column is added, use an Alembic migration with `server_default` (SQLite batch mode).
- Keep the server-authoritative timer and the rule that `correct_option` and `explanation` are never sent to students during an attempt.
- Run commands from the correct folder (`backend` for pytest and alembic, `frontend` for streamlit).
---
 
## 7. Please report back with
 
1. The exact root cause of the "nothing happens" bug.
2. The list of files changed.
3. Test results (`pytest` output summary).
4. Confirmation that you walked through the checklist in section 5 as `student1`.