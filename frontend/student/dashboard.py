import streamlit as st
import pandas as pd
from api import exams, results


def render():
    full_name = st.session_state.get("full_name") or st.session_state.get("user", {}).get("username", "Student")
    student_id = st.session_state.get("student_id") or "N/A"

    st.title("🎓 Student Portal")
    st.markdown(f"Welcome back, **{full_name}** (`{student_id}`)!")

    # Fetch available exams and past results
    _, av_exams, _ = exams.get_student_available_exams()
    av_exams = av_exams or []

    _, my_results, _ = results.get_student_history()
    my_results = my_results or []

    # Metrics
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Active / Available Exams</div>
            <div class="metric-value">{len([e for e in av_exams if e.get('is_available')])}</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Completed Examinations</div>
            <div class="metric-value">{len(my_results)}</div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        avg_pct = round(sum(r.get('percentage', 0.0) for r in my_results) / len(my_results), 1) if my_results else 0.0
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Average Performance</div>
            <div class="metric-value">{avg_pct}%</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.write("")

    # Available Exams Section
    st.subheader("📝 Available Examinations")
    active_now = [e for e in av_exams if e.get("is_available")]
    if not active_now:
        st.info("No active examinations available right now. Please check back later or review your schedule.")
    else:
        for exam_item in active_now:
            with st.container(border=True):
                col_info, col_btn = st.columns([7, 3])
                with col_info:
                    st.markdown(f"### {exam_item['title']} (`{exam_item['code']}`)")
                    st.write(f"**Subject:** {exam_item['subject_name'] or 'General'} &nbsp; | &nbsp; **Category:** {exam_item['category_name'] or 'Core'}")
                    st.write(f"⏱️ **Duration:** {exam_item['duration_minutes']} Mins &nbsp; | &nbsp; 🎯 **Marks:** {exam_item['total_marks']} &nbsp; | &nbsp; ❓ **Questions:** {exam_item['question_count']}")
                    if exam_item.get("description"):
                        st.caption(exam_item["description"])

                with col_btn:
                    st.write("")
                    st.write("")
                    attempt_status = exam_item.get("attempt_status")
                    if attempt_status == "in_progress":
                        st.info("⚠️ Session In Progress")
                        if st.button("▶️ Resume Examination", key=f"dash_resume_{exam_item['id']}", use_container_width=True, type="primary"):
                            with st.spinner("Resuming examination session..."):
                                ok, attempt_data, err = exams.start_exam_attempt(exam_item['id'])
                            if ok and attempt_data:
                                st.session_state.active_exam_id = exam_item['id']
                                st.session_state.active_attempt = attempt_data
                                st.session_state.exam_session = attempt_data
                                st.session_state.current_q_index = 0
                                st.session_state.student_nav = "Live Examination"
                                st.session_state.student_radio_nav = "Live Examination"
                                st.rerun()
                            else:
                                st.error(f"Cannot resume examination: {err}")
                    elif attempt_status in ["submitted", "timed_out"]:
                        st.success("✅ Completed")
                        if exam_item.get("result_id"):
                            if st.button("📊 View Scorecard", key=f"dash_res_{exam_item['id']}", use_container_width=True):
                                st.session_state.student_selected_result_id = exam_item["result_id"]
                                st.session_state.student_nav = "My Results"
                                st.session_state.student_radio_nav = "My Results"
                                st.rerun()
                    else:
                        if st.button("🎯 Give Exam", key=f"dash_start_{exam_item['id']}", use_container_width=True, type="primary"):
                            with st.spinner("Initializing examination and loading questions..."):
                                ok, attempt_data, err = exams.start_exam_attempt(exam_item['id'])
                            if ok and attempt_data:
                                st.session_state.active_exam_id = exam_item['id']
                                st.session_state.active_attempt = attempt_data
                                st.session_state.exam_session = attempt_data
                                st.session_state.current_q_index = 0
                                st.session_state.student_nav = "Live Examination"
                                st.session_state.student_radio_nav = "Live Examination"
                                st.rerun()
                            else:
                                st.error(f"Cannot start examination: {err}")

    st.write("")
    st.divider()

    # Recent Results Section
    st.subheader("📜 Recent Performance History")
    if not my_results:
        st.caption("You have not completed any examinations yet.")
    else:
        df = pd.DataFrame(my_results)
        display_df = df[["examination_title", "examination_code", "total_marks", "obtained_marks", "percentage", "status", "evaluated_at"]].copy()
        display_df.columns = ["Exam Title", "Code", "Total", "Obtained", "% Score", "Result", "Attempted At"]
        st.dataframe(display_df, use_container_width=True, hide_index=True)

        if st.button("📊 View Complete Scorecards", use_container_width=False):
            st.session_state.student_nav = "My Results"
            st.rerun()
