import streamlit as st
from api import exams


def render():
    st.title("📋 Examinations Catalog")
    st.markdown("Browse all scheduled, active, and upcoming examinations.")

    ok, exam_cards, err = exams.get_student_available_exams()
    if not ok or not exam_cards:
        st.error(f"Error loading examinations: {err}")
        return

    tab_active, tab_all = st.tabs(["🟢 Available to Attempt Now", "📁 All Scheduled Tests"])

    with tab_active:
        active_exams = [e for e in exam_cards if e.get("is_available")]
        if not active_exams:
            st.info("No examinations are currently active for you to attempt.")
        else:
            for exam in active_exams:
                with st.container(border=True):
                    c_info, c_action = st.columns([7, 3])
                    with c_info:
                        st.markdown(f"### {exam['title']} (`{exam['code']}`)")
                        st.write(f"📚 **Subject:** {exam['subject_name'] or 'General'} &nbsp; | &nbsp; **Category:** {exam['category_name'] or 'Core'}")
                        st.write(f"⏱️ **Duration:** {exam['duration_minutes']} Minutes &nbsp; | &nbsp; 🎯 **Marks:** {exam['total_marks']} &nbsp; | &nbsp; ❓ **Questions:** {exam['question_count']}")
                        st.caption(f"Valid from `{exam['start_time'][:16].replace('T', ' ')}` to `{exam['end_time'][:16].replace('T', ' ')} UTC`")
                        
                        with st.expander("📖 Examination Instructions"):
                            st.markdown(f"""
                            - **Duration:** The countdown timer begins as soon as you click Start.
                            - **Auto-Submission:** The exam will automatically submit when the server deadline expires.
                            - **Answer Persistence:** Your chosen options are saved immediately to the server.
                            - **Navigation:** You can navigate freely between questions using the Question Palette.
                            - **Mark for Review:** Flag questions if you wish to revisit them before final submission.
                            """)

                    with c_action:
                        st.write("")
                        st.write("")
                        status = exam.get("attempt_status")
                        if status == "in_progress":
                            st.warning("⚠️ Session In Progress")
                            if st.button("▶️ Resume Examination", key=f"avail_res_{exam['id']}", use_container_width=True, type="primary"):
                                with st.spinner("Resuming examination session..."):
                                    ok, attempt_data, err = exams.start_exam_attempt(exam['id'])
                                if ok and attempt_data:
                                    st.session_state.active_exam_id = exam['id']
                                    st.session_state.active_attempt = attempt_data
                                    st.session_state.exam_session = attempt_data
                                    st.session_state.current_q_index = 0
                                    st.session_state.student_nav = "Live Examination"
                                    st.session_state.student_radio_nav = "Live Examination"
                                    st.rerun()
                                else:
                                    st.error(f"Cannot resume examination: {err}")
                        elif status in ["submitted", "timed_out"]:
                            st.success("✅ Already Completed")
                            if exam.get("result_id"):
                                if st.button("📊 View Result", key=f"avail_view_res_{exam['id']}", use_container_width=True):
                                    st.session_state.student_selected_result_id = exam["result_id"]
                                    st.session_state.student_nav = "My Results"
                                    st.session_state.student_radio_nav = "My Results"
                                    st.rerun()
                        else:
                            if st.button("🎯 Give Exam", key=f"avail_start_{exam['id']}", use_container_width=True, type="primary"):
                                with st.spinner("Initializing examination and loading questions..."):
                                    ok, attempt_data, err = exams.start_exam_attempt(exam['id'])
                                if ok and attempt_data:
                                    st.session_state.active_exam_id = exam['id']
                                    st.session_state.active_attempt = attempt_data
                                    st.session_state.exam_session = attempt_data
                                    st.session_state.current_q_index = 0
                                    st.session_state.student_nav = "Live Examination"
                                    st.session_state.student_radio_nav = "Live Examination"
                                    st.rerun()
                                else:
                                    st.error(f"Cannot start examination: {err}")

    with tab_all:
        for exam in exam_cards:
            status = exam.get("attempt_status")
            if status in ["submitted", "timed_out"]:
                badge = "<span class='badge badge-success'>COMPLETED</span>"
            elif status == "in_progress":
                badge = "<span class='badge badge-warning'>IN PROGRESS</span>"
            elif exam.get("is_available"):
                badge = "<span class='badge badge-info'>AVAILABLE</span>"
            else:
                badge = "<span class='badge badge-danger'>CLOSED / UPCOMING</span>"

            with st.container(border=True):
                col_m, col_b = st.columns([7, 3])
                with col_m:
                    st.markdown(f"**{exam['title']}** (`{exam['code']}`) &nbsp; {badge}", unsafe_allow_html=True)
                    st.caption(f"Duration: {exam['duration_minutes']} mins | Questions: {exam['question_count']} | Marks: {exam['total_marks']}")
                with col_b:
                    if status in ["submitted", "timed_out"] and exam.get("result_id"):
                        if st.button("📊 View Result", key=f"view_res_all_{exam['id']}", use_container_width=True):
                            st.session_state.student_selected_result_id = exam["result_id"]
                            st.session_state.student_nav = "My Results"
                            st.session_state.student_radio_nav = "My Results"
                            st.rerun()
                    elif status == "in_progress":
                        if st.button("▶️ Resume", key=f"res_all_{exam['id']}", type="primary", use_container_width=True):
                            ok, attempt_data, err = exams.start_exam_attempt(exam['id'])
                            if ok and attempt_data:
                                st.session_state.active_exam_id = exam['id']
                                st.session_state.active_attempt = attempt_data
                                st.session_state.exam_session = attempt_data
                                st.session_state.current_q_index = 0
                                st.session_state.student_nav = "Live Examination"
                                st.session_state.student_radio_nav = "Live Examination"
                                st.rerun()
                            else:
                                st.error(f"Cannot resume examination: {err}")
                    elif exam.get("is_available"):
                        if st.button("🎯 Give Exam", key=f"start_all_{exam['id']}", type="primary", use_container_width=True):
                            ok, attempt_data, err = exams.start_exam_attempt(exam['id'])
                            if ok and attempt_data:
                                st.session_state.active_exam_id = exam['id']
                                st.session_state.active_attempt = attempt_data
                                st.session_state.exam_session = attempt_data
                                st.session_state.current_q_index = 0
                                st.session_state.student_nav = "Live Examination"
                                st.session_state.student_radio_nav = "Live Examination"
                                st.rerun()
                            else:
                                st.error(f"Cannot start examination: {err}")
