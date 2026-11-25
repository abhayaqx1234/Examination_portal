from datetime import datetime, timezone
import streamlit as st
import streamlit.components.v1 as components
from api import exams


def render():
    exam_id = st.session_state.get("active_exam_id")

    # If active_exam_id not in session, attempt rehydration from active_attempt or backend
    if not exam_id:
        active_att = st.session_state.get("active_attempt")
        if active_att and active_att.get("examination_id"):
            exam_id = active_att["examination_id"]
            st.session_state.active_exam_id = exam_id
        else:
            # Check backend for any active in-progress attempt
            ok_av, av_list, _ = exams.get_student_available_exams()
            if ok_av and av_list:
                for ex in av_list:
                    if ex.get("attempt_status") == "in_progress":
                        exam_id = ex["id"]
                        st.session_state.active_exam_id = exam_id
                        break

    if not exam_id:
        st.info("ℹ️ No active examination selected. Please go to **Available Examinations** to start an exam.")
        if st.button("⬅️ View Available Examinations", type="primary"):
            st.session_state.student_nav = "Available Examinations"
            st.rerun()
        return

    # Initialize or resume attempt on backend (idempotent rehydration)
    if "exam_session" not in st.session_state or st.session_state.exam_session.get("examination_id") != exam_id:
        with st.spinner("Connecting to examination server and synchronizing attempt..."):
            ok, attempt_data, err = exams.start_exam_attempt(exam_id)
            if not ok or not attempt_data:
                st.error(f"🚫 Unable to start or resume examination: {err}")
                col_back, _ = st.columns([3, 7])
                with col_back:
                    if st.button("⬅️ Return to Catalog", use_container_width=True):
                        st.session_state.active_exam_id = None
                        if "active_attempt" in st.session_state:
                            del st.session_state.active_attempt
                        st.session_state.student_nav = "Available Examinations"
                        st.rerun()
                return

            st.session_state.exam_session = attempt_data
            st.session_state.active_attempt = attempt_data
            if "current_q_index" not in st.session_state:
                st.session_state.current_q_index = 0
            if "visited_q_ids" not in st.session_state:
                st.session_state.visited_q_ids = set()

    session_data = st.session_state.exam_session
    attempt_id = session_data["attempt_id"]
    questions_list = session_data.get("questions", [])
    total_questions = len(questions_list)

    if total_questions == 0:
        st.error("⚠️ This examination currently has no questions assigned. Please contact the administrator.")
        if st.button("⬅️ Back to Available Examinations"):
            st.session_state.active_exam_id = None
            st.session_state.student_nav = "Available Examinations"
            st.rerun()
        return

    # Ensure saved_answers dictionary exists
    if "saved_answers" not in session_data or not isinstance(session_data["saved_answers"], dict):
        session_data["saved_answers"] = {}
    saved_answers = session_data["saved_answers"]

    # Calculate real-time remaining countdown from server deadline
    deadline_str = session_data["server_deadline"]
    try:
        deadline_dt = datetime.fromisoformat(deadline_str)
        if deadline_dt.tzinfo is None:
            deadline_dt = deadline_dt.replace(tzinfo=timezone.utc)
    except Exception:
        deadline_dt = datetime.now(timezone.utc)

    now_utc = datetime.now(timezone.utc)
    remaining_seconds = max(0, int((deadline_dt - now_utc).total_seconds()))

    # Check for expiration
    if remaining_seconds <= 0:
        st.warning("⏱️ The examination deadline has expired! Submitting your answers now...")
        sub_ok, sub_data, _ = exams.submit_exam_attempt(attempt_id, is_timeout=True)
        st.session_state.active_exam_id = None
        if "active_attempt" in st.session_state:
            del st.session_state.active_attempt
        if "exam_session" in st.session_state:
            del st.session_state.exam_session
        if sub_ok and sub_data and sub_data.get("result_id"):
            st.session_state.student_selected_result_id = sub_data["result_id"]
        st.session_state.student_nav = "My Results"
        st.rerun()

    hours = remaining_seconds // 3600
    minutes = (remaining_seconds % 3600) // 60
    seconds = remaining_seconds % 60
    timer_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}" if hours > 0 else f"{minutes:02d}:{seconds:02d}"

    # Current question pointer
    curr_idx = st.session_state.get("current_q_index", 0)
    if curr_idx >= total_questions:
        curr_idx = total_questions - 1
        st.session_state.current_q_index = curr_idx

    curr_q = questions_list[curr_idx]
    if "visited_q_ids" not in st.session_state:
        st.session_state.visited_q_ids = set()
    st.session_state.visited_q_ids.add(curr_q["id"])

    # Lookup saved state for current question
    curr_saved = saved_answers.get(str(curr_q["id"])) or saved_answers.get(curr_q["id"]) or {}
    current_selected_opt = curr_saved.get("selected_option")
    is_review_flagged = curr_saved.get("is_marked_for_review", False)

    # ==========================================
    # TOP SECTION: Exam Banner & Live JS Timer
    # ==========================================
    exam_title = session_data.get("examination_title", "Online Examination")
    exam_code = session_data.get("examination_code", "EXAM")
    q_marks = curr_q.get("marks", 1.0)
    q_neg = curr_q.get("negative_marks", 0.0)

    timer_html = f"""
    <div style="background: linear-gradient(135deg, #1E3A8A, #1D4ED8); color: white; padding: 14px 22px; border-radius: 8px; display: flex; align-items: center; justify-content: space-between; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);">
        <div>
            <h3 style="margin: 0; color: white; font-size: 19px; font-weight: 700;">{exam_title} ({exam_code})</h3>
            <span style="font-size: 13px; opacity: 0.9;">Total Questions: {total_questions} &nbsp;|&nbsp; Question {curr_idx + 1} Marks: +{q_marks} / -{q_neg}</span>
        </div>
        <div style="text-align: right;">
            <div style="font-size: 11px; text-transform: uppercase; letter-spacing: 0.5px; opacity: 0.85;">Remaining Time</div>
            <div id="live-timer-digits" style="font-size: 22px; font-weight: 700; letter-spacing: 1px; background: rgba(255,255,255,0.2); padding: 4px 14px; border-radius: 6px; display: inline-block; font-family: monospace;">
                ⏱️ {timer_str}
            </div>
        </div>
    </div>
    <script>
        let remaining = {remaining_seconds};
        const digitsEl = document.getElementById("live-timer-digits");
        function tick() {{
            if (remaining <= 0) {{
                digitsEl.innerText = "⏱️ 00:00 - TIME EXPIRED";
                digitsEl.style.color = "#FFCDD2";
                return;
            }}
            let h = Math.floor(remaining / 3600);
            let m = Math.floor((remaining % 3600) / 60);
            let s = remaining % 60;
            let str = (h > 0 ? (h < 10 ? "0"+h : h) + ":" : "") + 
                      (m < 10 ? "0"+m : m) + ":" + 
                      (s < 10 ? "0"+s : s);
            digitsEl.innerText = "⏱️ " + str;
            remaining--;
        }}
        setInterval(tick, 1000);
    </script>
    """
    components.html(timer_html, height=88)

    # ==========================================
    # MAIN SECTION: Split into 2 Columns
    # Left: Question statement & options (68%)
    # Right: Palette & status (32%)
    # ==========================================
    col_left, col_right = st.columns([68, 32])

    with col_left:
        # Question header with modern badge pills
        diff = curr_q.get("difficulty", "medium").lower()
        diff_badge = {"easy": "badge-success", "medium": "badge-warning", "hard": "badge-danger"}.get(diff, "badge-neutral")
        topic_chip = f"<span class='badge badge-primary'>📌 {curr_q.get('topic_name')}</span>" if curr_q.get('topic_name') else ""

        st.markdown(f"""
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 4px;">
            <div>
                <span style="font-size: 20px; font-weight: 800; color: #0F172A;">Question {curr_idx + 1}</span>
                <span style="font-size: 14px; font-weight: 500; color: #64748B;"> / {total_questions}</span>
            </div>
            <div style="display: flex; gap: 6px;">
                {topic_chip}
                <span class='badge {diff_badge}'>🎯 {diff.capitalize()}</span>
                <span class='badge badge-info'>+{q_marks} Marks</span>
                <span class='badge badge-danger'>-{q_neg} Penalty</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Question Statement Box
        st.markdown(f"""
        <div class="question-statement-box">
            {curr_q['question_text']}
        </div>
        """, unsafe_allow_html=True)

        # Options Mapping
        options_map = {
            "A": curr_q["option_a"],
            "B": curr_q["option_b"],
            "C": curr_q["option_c"],
            "D": curr_q["option_d"]
        }
        option_labels = [f"**({k})** {v}" for k, v in options_map.items()]

        # Determine default index for radio button
        default_opt_index = None
        if current_selected_opt in ["A", "B", "C", "D"]:
            default_opt_index = ["A", "B", "C", "D"].index(current_selected_opt)

        radio_key = f"radio_q_{curr_q['id']}"
        selected_radio = st.radio(
            "Select your answer:",
            options=range(4),
            format_func=lambda i: option_labels[i],
            index=default_opt_index,
            key=radio_key
        )

        chosen_letter = ["A", "B", "C", "D"][selected_radio] if selected_radio is not None else None

        # Auto-save immediately if radio changed
        if chosen_letter != current_selected_opt:
            exams.save_exam_answer(attempt_id, curr_q["id"], chosen_letter, is_review_flagged)
            saved_answers[str(curr_q["id"])] = {
                "question_id": curr_q["id"],
                "selected_option": chosen_letter,
                "is_marked_for_review": is_review_flagged
            }
            current_selected_opt = chosen_letter

        # Mark for review checkbox
        check_rev_key = f"check_rev_{curr_q['id']}"
        marked_review = st.checkbox(
            "🚩 Mark this question for review (flag for later)",
            value=is_review_flagged,
            key=check_rev_key
        )

        # Auto-save review flag if changed
        if marked_review != is_review_flagged:
            exams.save_exam_answer(attempt_id, curr_q["id"], chosen_letter, marked_review)
            saved_answers[str(curr_q["id"])] = {
                "question_id": curr_q["id"],
                "selected_option": chosen_letter,
                "is_marked_for_review": marked_review
            }
            is_review_flagged = marked_review

        # Bottom Navigation Controls
        st.write("")
        nav_prev, nav_save, nav_clear = st.columns([3, 4, 3])

        with nav_prev:
            if st.button("⬅️ Previous Question", disabled=(curr_idx == 0), use_container_width=True):
                exams.save_exam_answer(attempt_id, curr_q["id"], chosen_letter, marked_review)
                saved_answers[str(curr_q["id"])] = {
                    "question_id": curr_q["id"],
                    "selected_option": chosen_letter,
                    "is_marked_for_review": marked_review
                }
                st.session_state.current_q_index = max(0, curr_idx - 1)
                st.rerun()

        with nav_save:
            btn_save_label = "💾 Save & Next ➡️" if curr_idx < total_questions - 1 else "💾 Save Answer"
            if st.button(btn_save_label, type="primary", use_container_width=True):
                s_ok, _, s_err = exams.save_exam_answer(attempt_id, curr_q["id"], chosen_letter, marked_review)
                if s_ok:
                    saved_answers[str(curr_q["id"])] = {
                        "question_id": curr_q["id"],
                        "selected_option": chosen_letter,
                        "is_marked_for_review": marked_review
                    }
                    if curr_idx < total_questions - 1:
                        st.session_state.current_q_index = curr_idx + 1
                    st.rerun()
                else:
                    st.error(f"Failed to persist answer: {s_err}")

        with nav_clear:
            if st.button("🧹 Clear Choice", use_container_width=True):
                exams.save_exam_answer(attempt_id, curr_q["id"], None, marked_review)
                if str(curr_q["id"]) in saved_answers:
                    saved_answers[str(curr_q["id"])]["selected_option"] = None
                if curr_q["id"] in saved_answers:
                    saved_answers[curr_q["id"]]["selected_option"] = None
                # Clear radio state key
                st.session_state[radio_key] = None
                st.rerun()

    with col_right:
        st.subheader("🧭 Question Palette")

        # Calculate counts
        answered_count = 0
        marked_count = 0
        unanswered_count = 0
        not_visited_count = 0

        for q in questions_list:
            q_id = q["id"]
            ans_info = saved_answers.get(str(q_id)) or saved_answers.get(q_id) or {}
            has_sel = ans_info.get("selected_option") is not None
            is_rev = ans_info.get("is_marked_for_review", False)

            if is_rev:
                marked_count += 1
            elif has_sel:
                answered_count += 1
            elif q_id in st.session_state.visited_q_ids:
                unanswered_count += 1
            else:
                not_visited_count += 1

        # Summary legend
        st.markdown(f"""
        <div style="font-size: 13px; line-height: 1.9; margin-bottom: 15px; background: #F1F5F9; padding: 10px 14px; border-radius: 6px;">
            <div><span class="palette-btn palette-answered" style="width:14px;height:14px;display:inline-block;vertical-align:middle;border-radius:3px;margin-right:6px;"></span> <b>Answered:</b> {answered_count}</div>
            <div><span class="palette-btn palette-unanswered" style="width:14px;height:14px;display:inline-block;vertical-align:middle;border-radius:3px;margin-right:6px;"></span> <b>Not Answered:</b> {unanswered_count}</div>
            <div><span class="palette-btn palette-review" style="width:14px;height:14px;display:inline-block;vertical-align:middle;border-radius:3px;margin-right:6px;"></span> <b>Marked for Review:</b> {marked_count}</div>
            <div><span class="palette-btn palette-not-visited" style="width:14px;height:14px;display:inline-block;vertical-align:middle;border-radius:3px;margin-right:6px;"></span> <b>Not Visited:</b> {not_visited_count}</div>
        </div>
        """, unsafe_allow_html=True)

        # Render Question Grid (5 buttons per row)
        cols_per_row = 5
        for row_start in range(0, total_questions, cols_per_row):
            row_cols = st.columns(cols_per_row)
            for i in range(cols_per_row):
                q_num_idx = row_start + i
                if q_num_idx < total_questions:
                    target_q = questions_list[q_num_idx]
                    target_id = target_q["id"]

                    ans_info = saved_answers.get(str(target_id)) or saved_answers.get(target_id) or {}
                    has_sel = ans_info.get("selected_option") is not None
                    is_rev = ans_info.get("is_marked_for_review", False)

                    icon = ""
                    if is_rev:
                        icon = "🚩 "
                    elif has_sel:
                        icon = "✅ "
                    elif target_id in st.session_state.visited_q_ids:
                        icon = "⚪ "

                    btn_label = f"{icon}{q_num_idx + 1}"
                    is_current = (q_num_idx == curr_idx)

                    with row_cols[i]:
                        if st.button(btn_label, key=f"pal_{target_id}", type="primary" if is_current else "secondary", use_container_width=True):
                            # Auto-save current question before jumping
                            exams.save_exam_answer(attempt_id, curr_q["id"], chosen_letter, marked_review)
                            saved_answers[str(curr_q["id"])] = {
                                "question_id": curr_q["id"],
                                "selected_option": chosen_letter,
                                "is_marked_for_review": marked_review
                            }
                            st.session_state.current_q_index = q_num_idx
                            st.rerun()

        st.write("---")
        # Final Submission Section
        st.subheader("🏁 Finish Test")
        with st.expander("Submit Examination", expanded=False):
            st.markdown(f"""
            **Status Summary:**
            - Answered: **{answered_count}** / {total_questions}
            - Marked for Review: **{marked_count}**
            - Unanswered: **{total_questions - answered_count}**
            """)
            st.warning("Are you sure you want to finalize and submit your examination? Once submitted, answers cannot be edited.")
            if st.button("🔴 Confirm & Submit Examination", type="primary", use_container_width=True):
                with st.spinner("Submitting and calculating your results..."):
                    # Save current state before submitting
                    exams.save_exam_answer(attempt_id, curr_q["id"], chosen_letter, marked_review)
                    sub_ok, sub_data, sub_err = exams.submit_exam_attempt(attempt_id, is_timeout=False)
                if sub_ok:
                    st.success("Examination submitted and evaluated successfully!")
                    st.session_state.active_exam_id = None
                    if "active_attempt" in st.session_state:
                        del st.session_state.active_attempt
                    if "exam_session" in st.session_state:
                        del st.session_state.exam_session
                    if sub_data and sub_data.get("result_id"):
                        st.session_state.student_selected_result_id = sub_data["result_id"]
                    st.session_state.student_nav = "My Results"
                    st.rerun()
                else:
                    st.error(f"Submission failed: {sub_err}")
