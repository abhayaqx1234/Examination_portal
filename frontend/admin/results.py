import streamlit as st
import pandas as pd
import plotly.express as px
from api import results, exams


def render():
    st.title("📈 Results Management & Analytics")
    st.markdown("Inspect examination performance, candidate score distributions, and individual response sheets.")

    # Fetch examinations
    ok, ex_data, err = exams.get_examinations(limit=100)
    if not ok or not ex_data or not ex_data.get("examinations"):
        st.info("No examinations available to analyze.")
        return

    exam_list = ex_data["examinations"]
    exam_options = {f"{e['title']} ({e['code']})": e["id"] for e in exam_list}

    # Pre-selection if navigated from examinations page
    default_index = 0
    preselected_id = st.session_state.get("admin_selected_exam_results")
    if preselected_id:
        for idx, (lbl, eid) in enumerate(exam_options.items()):
            if eid == preselected_id:
                default_index = idx
                break

    selected_exam_label = st.selectbox("Select Examination to Analyze", list(exam_options.keys()), index=default_index)
    selected_exam_id = exam_options[selected_exam_label]

    # Fetch summary
    s_ok, summary, s_err = results.get_exam_summary(selected_exam_id)
    if not s_ok or not summary:
        st.error(f"Error loading exam results: {s_err}")
        return

    total_attempts = summary.get("total_attempts", 0)
    if total_attempts == 0:
        st.warning(f"No candidates have attempted this examination yet.")
        return

    # Metric Cards
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""
        <div class="metric-card metric-card-top-blue">
            <div class="metric-label">Total Submissions</div>
            <div class="metric-value">{total_attempts}</div>
            <div class="metric-subtext">Completed attempts</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="metric-card metric-card-top-green">
            <div class="metric-label">Pass Percentage</div>
            <div class="metric-value">{summary.get('pass_percentage', 0.0)}%</div>
            <div class="metric-subtext">Met passing mark threshold</div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="metric-card metric-card-top-indigo">
            <div class="metric-label">Average Score</div>
            <div class="metric-value">{summary.get('average_score', 0.0)}</div>
            <div class="metric-subtext">Cohort mean marks</div>
        </div>
        """, unsafe_allow_html=True)
    with c4:
        st.markdown(f"""
        <div class="metric-card metric-card-top-amber">
            <div class="metric-label">Highest Score</div>
            <div class="metric-value">{summary.get('highest_score', 0.0)}</div>
            <div class="metric-subtext">Top candidate performance</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    
    # Score Distribution Chart
    candidate_results = summary.get("results", [])
    if candidate_results:
        df = pd.DataFrame(candidate_results)
        
        st.subheader("📊 Candidate Score Distribution")
        fig = px.histogram(
            df,
            x="obtained_marks",
            nbins=10,
            title=f"Score Frequencies for {summary.get('examination_title')}",
            labels={"obtained_marks": "Marks Obtained"},
            color="status",
            color_discrete_map={"PASSED": "#10B981", "FAILED": "#EF4444"}
        )
        fig.update_layout(bargap=0.1, height=320, margin=dict(t=30, b=20, l=20, r=20))
        st.plotly_chart(fig, use_container_width=True)

        st.divider()
        st.subheader("📋 Candidate Performance Roster")
        
        display_df = df[[
            "student_roll_no", "student_name", "attempted_questions",
            "correct_answers", "incorrect_answers", "unattempted_questions",
            "obtained_marks", "total_marks", "percentage", "status"
        ]].copy()
        display_df.columns = [
            "Roll No", "Student Name", "Attempted", "Correct", "Wrong", "Blank",
            "Obtained", "Total", "% Score", "Result"
        ]
        st.dataframe(display_df, use_container_width=True, hide_index=True)

        # Detailed Response Sheet Viewer
        st.write("")
        st.subheader("🔍 Inspect Candidate Response Sheet")
        cand_map = {f"{r['student_name']} ({r['student_roll_no']}) - Score: {r['obtained_marks']}/{r['total_marks']}": r['id'] for r in candidate_results}
        chosen_cand = st.selectbox("Choose Candidate Result", list(cand_map.keys()))

        if chosen_cand:
            chosen_res_id = cand_map[chosen_cand]
            r_ok, r_detail, r_err = results.get_result_by_id(chosen_res_id)
            if r_ok and r_detail and r_detail.get("question_breakdown"):
                with st.expander(f"Response breakdown for {chosen_cand}", expanded=True):
                    for idx, q_item in enumerate(r_detail["question_breakdown"], start=1):
                        is_corr = q_item.get("is_correct")
                        status_str = "✅ Correct" if is_corr is True else ("❌ Incorrect" if is_corr is False else "⚪ Not Attempted")
                        st.markdown(f"**Q{idx}. {q_item['question_text']}** ({status_str} | Marks: `{q_item['marks_awarded']}`)")
                        st.write(f"- Candidate Answer: `{q_item.get('selected_option') or 'None'}`")
                        st.write(f"- Correct Answer: `{q_item.get('correct_option')}`")
                        if q_item.get("explanation"):
                            st.caption(f"Explanation: {q_item['explanation']}")
                        st.write("---")
