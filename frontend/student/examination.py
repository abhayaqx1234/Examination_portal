from datetime import datetime, timezone
import streamlit as st
from api import exams


def render():
    exam_id = st.session_state.get("active_exam_id")
    if not exam_id:
        st.info("No active examination selected. Please go to 'Available Examinations' and select an exam to start.")
        if st.button("⬅️ View Available Examinations"):
            st.session_state.student_nav = "Available Examinations"
            st.rerun()
        return

    # Initialize or resume attempt on backend
    if "exam_session" not in st.session_state or st.session_state.exam_session.get("examination_id") != exam_id:
        with st.spinner("Connecting to examination server and synchronizing session..."):
            ok, attempt_data, err = exams.start_exam_attempt(exam_id)
            if not ok or not attempt_data:
                st.error(f"Unable to start or resume examination: {err}")
                if st.button("⬅️ Back to Catalog"):
                    st.session_state.active_exam_id = None
                    st.session_state.student_nav = "Available Examinations"
                    st.rerun()
                return

            st.session_state.exam_session = attempt_data
            st.session_state.current_q_index = 0
            st.session_state.visited_q_ids = set()

    session_data = st.session_state.exam_session
    attempt_id = session_data["attempt_id"]
    questions_list = session_data["questions"]
    total_questions = len(questions_list)

    if total_questions == 0:
        st.error("This examination currently has no questions assigned.")
        return

    # Calculate real-time remaining countdown from server deadline
    deadline_str = session_data["server_deadline"]
    try:
        # Parse ISO format deadline
        deadline_dt = datetime.fromisoformat(deadline_str)
        if deadline_dt.tzinfo is None:
            deadline_dt = deadline_dt.replace(tzinfo=timezone.utc)
    except Exception:
        deadline_dt = datetime.now(timezone.utc)

    now_utc = datetime.now(timezone.utc)
    remaining_seconds = int((deadline_dt - now_utc).total_seconds())

    # Check for expiration
    if remaining_seconds <= 0:
        st.warning("⏱️ The examination deadline has expired! Submitting your answers now...")
        sub_ok, sub_data, _ = exams.submit_exam_attempt(attempt_id, is_timeout=True)
        st.session_state.active_exam_id = None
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
    curr_q = questions_list[curr_idx]
    st.session_state.visited_q_ids.add(curr_q["id"])

    # Local saved answers cache
    saved_answers = session_data.get("saved_answers", {})
    curr_saved = saved_answers.get(str(curr_q["id"])) or saved_answers.get(curr_q["id"]) or {}
    current_selected_opt = curr_saved.get("selected_option")
    is_review_flagged = curr_saved.get("is_marked_for_review", False)

    # ==========================================
    # TOP SECTION: Exam Banner & Timer
    # ==========================================
    st.markdown(f"""
    <div class="timer-box">
        <div>
            <h3 style="margin: 0; color: white;">{session_data['examination_title']} ({session_data['examination_code']})</h3>
            <span style="font-size: 13px; opacity: 0.9;">Total Questions: {total_questions} | Marks: +{curr_q['marks']} / -{curr_q['negative_marks']}</span>
        </div>
        <div style="text-align: right;">
            <div style="font-size: 11px; text-transform: uppercase; letter-spacing: 0.5px;">Remaining Time</div>
            <div class="timer-digits">⏱️ {timer_str}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ==========================================
    # MAIN SECTION: Split into 2 Columns
    # Left: Question statement & options (65%)
    # Right: Palette & status (35%)
    # ==========================================
    col_left, col_right = st.columns([7, 3])

    with col_left:
        st.markdown(f"#### Question {curr_idx + 1} of {total_questions}")
        st.markdown(f"**Difficulty:** `{curr_q.get('difficulty', 'medium').capitalize()}` &nbsp;|&nbsp; **Marks:** `+{curr_q['marks']}` &nbsp;|&nbsp; **Penalty:** `-{curr_q['negative_marks']}`")
        
        # Question Statement
        st.markdown(f"""
        <div style="background-color: #F8FAFC; border-left: 4px solid #2563EB; padding: 15px; border-radius: 4px; margin: 15px 0; font-size: 16px; font-weight: 500;">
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

        # Determine default index
        default_opt_index = None
        if current_selected_opt in ["A", "B", "C", "D"]:
            default_opt_index = ["A", "B", "C", "D"].index(current_selected_opt)

        selected_radio = st.radio(
            "Select your answer:",
            options=range(4),
            format_func=lambda i: option_labels[i],
            index=default_opt_index,
            key=f"radio_q_{curr_q['id']}"
        )

        chosen_letter = ["A", "B", "C", "D"][selected_radio] if selected_radio is not None else None

        # Mark for review checkbox
        marked_review = st.checkbox(
            "🚩 Mark this question for review",
            value=is_review_flagged,
            key=f"check_rev_{curr_q['id']}"
        )

        # Bottom Navigation Controls
        st.write("")
        nav_prev, nav_save, nav_clear = st.columns([3, 4, 3])

        with nav_prev:
            if st.button("⬅️ Previous Question", disabled=(curr_idx == 0), use_container_width=True):
                # Save before leaving
                exams.save_exam_answer(attempt_id, curr_q["id"], chosen_letter, marked_review)
                session_data["saved_answers"][str(curr_q["id"])] = {
                    "question_id": curr_q["id"],
                    "selected_option": chosen_letter,
                    "is_marked_for_review": marked_review
                }
                st.session_state.current_q_index = max(0, curr_idx - 1)
                st.rerun()

        with nav_save:
            btn_save_label = "💾 Save & Next ➡️" if curr_idx < total_questions - 1 else "💾 Save Answer"
            if st.button(btn_save_label, type="primary", use_container_width=True):
                # Save answer to server
                s_ok, _, s_err = exams.save_exam_answer(attempt_id, curr_q["id"], chosen_letter, marked_review)
                if s_ok:
                    session_data["saved_answers"][str(curr_q["id"])] = {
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
                if str(curr_q["id"]) in session_data["saved_answers"]:
                    session_data["saved_answers"][str(curr_q["id"])]["selected_option"] = None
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
        <div style="font-size: 13px; line-height: 1.8; margin-bottom: 15px;">
            <span class="palette-btn palette-answered" style="width:16px;height:16px;margin:0 4px;"></span> <b>Answered:</b> {answered_count}<br>
            <span class="palette-btn palette-unanswered" style="width:16px;height:16px;margin:0 4px;"></span> <b>Not Answered:</b> {unanswered_count}<br>
            <span class="palette-btn palette-review" style="width:16px;height:16px;margin:0 4px;"></span> <b>Marked for Review:</b> {marked_count}<br>
            <span class="palette-btn palette-not-visited" style="width:16px;height:16px;margin:0 4px;"></span> <b>Not Visited:</b> {not_visited_count}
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
                    
                    # Determine button label & state
                    ans_info = saved_answers.get(str(target_id)) or saved_answers.get(target_id) or {}
                    has_sel = ans_info.get("selected_option") is not None
                    is_rev = ans_info.get("is_marked_for_review", False)

                    icon = ""
                    if is_rev:
                        icon = "🚩 "
                    elif has_sel:
                        icon = "✅ "

                    btn_label = f"{icon}{q_num_idx + 1}"
                    is_current = (q_num_idx == curr_idx)

                    with row_cols[i]:
                        if st.button(btn_label, key=f"pal_{target_id}", type="primary" if is_current else "secondary", use_container_width=True):
                            # Auto-save current question before jumping
                            exams.save_exam_answer(attempt_id, curr_q["id"], chosen_letter, marked_review)
                            session_data["saved_answers"][str(curr_q["id"])] = {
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
            st.warning("Are you sure you want to finalize and submit your examination? Once submitted, answers cannot be edited.")
            if st.button("🔴 Confirm & Submit Examination", type="primary", use_container_width=True):
                # Save current state before submitting
                exams.save_exam_answer(attempt_id, curr_q["id"], chosen_letter, marked_review)
                sub_ok, sub_data, sub_err = exams.submit_exam_attempt(attempt_id, is_timeout=False)
                if sub_ok:
                    st.success("Examination submitted and evaluated successfully!")
                    st.session_state.active_exam_id = None
                    if "exam_session" in st.session_state:
                        del st.session_state.exam_session
                    if sub_data and sub_data.get("result_id"):
                        st.session_state.student_selected_result_id = sub_data["result_id"]
                    st.session_state.student_nav = "My Results"
                    st.rerun()
                else:
                    st.error(f"Submission failed: {sub_err}")
