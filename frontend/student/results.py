import streamlit as st
from api import results


def render():
    st.title("🏆 Examination Results & Scorecard")
    st.markdown("Review your test performance, marks breakdown, and evaluated response sheets.")

    ok, history, err = results.get_student_history()
    if not ok or not history:
        st.info("You do not have any evaluated examination results yet.")
        return

    # Map results
    res_map = {f"{r['examination_title']} ({r['examination_code']}) - {r['evaluated_at'][:10]}": r['id'] for r in history}

    # Preselection handling
    default_idx = 0
    preselected = st.session_state.get("student_selected_result_id")
    if preselected:
        for idx, (lbl, rid) in enumerate(res_map.items()):
            if rid == preselected:
                default_idx = idx
                break

    chosen_label = st.selectbox("Select Examination Result", list(res_map.keys()), index=default_idx)
    chosen_id = res_map[chosen_label]

    # Fetch detailed result
    d_ok, res_detail, d_err = results.get_result_by_id(chosen_id)
    if not d_ok or not res_detail:
        st.error(f"Error fetching result details: {d_err}")
        return

    # Check permission
    can_view = res_detail.get("can_view_answers", True)
    if not can_view:
        st.warning(f"🔒 {res_detail.get('message', 'Result details are restricted by examination policy.')}")
        return

    # Summary Hero Banner
    is_passed = res_detail.get("is_passed", False)
    status_str = "PASSED" if is_passed else "FAILED"
    status_color = "#10B981" if is_passed else "#EF4444"
    bg_color = "#ECFDF5" if is_passed else "#FEF2F2"

    st.markdown(f"""
    <div style="background-color: {bg_color}; border: 2px solid {status_color}; border-radius: 10px; padding: 25px; margin-bottom: 25px; text-align: center;">
        <h2 style="color: {status_color}; margin: 0;">FINAL STATUS: {status_str}</h2>
        <div style="font-size: 36px; font-weight: 800; color: #1E3A8A; margin: 10px 0;">
            {res_detail.get('obtained_marks', 0.0)} <span style="font-size: 20px; font-weight: 500; color: #64748B;">/ {res_detail.get('total_marks', 0.0)} Marks</span>
        </div>
        <div style="font-size: 18px; font-weight: 600; color: #334155;">
            Score Percentage: <b>{res_detail.get('percentage', 0.0)}%</b> (Passing Criteria: {res_detail.get('pass_percentage', 40.0)}%)
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Detailed Metric Cards
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Total Questions</div>
            <div class="metric-value">{res_detail.get('total_questions', 0)}</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Correct Answers</div>
            <div class="metric-value" style="color: #10B981;">{res_detail.get('correct_answers', 0)}</div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Incorrect Answers</div>
            <div class="metric-value" style="color: #EF4444;">{res_detail.get('incorrect_answers', 0)}</div>
        </div>
        """, unsafe_allow_html=True)
    with c4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Unattempted</div>
            <div class="metric-value" style="color: #64748B;">{res_detail.get('unattempted_questions', 0)}</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.write("")

    # Question Breakdown Section
    breakdown = res_detail.get("question_breakdown")
    if breakdown:
        st.subheader("📝 Question Breakdown & Solutions")
        for idx, q in enumerate(breakdown, start=1):
            is_corr = q.get("is_correct")
            if is_corr is True:
                badge = "<span class='badge badge-success'>CORRECT (+{})</span>".format(q['marks_awarded'])
            elif is_corr is False:
                badge = "<span class='badge badge-danger'>WRONG ({})</span>".format(q['marks_awarded'])
            else:
                badge = "<span class='badge badge-warning'>UNATTEMPTED (0)</span>"

            with st.expander(f"Question {idx}: {q['question_text'][:70]}..."):
                st.markdown(f"**Statement:**\n> {q['question_text']}")
                st.markdown(f"**Status:** {badge}", unsafe_allow_html=True)

                col_o1, col_o2 = st.columns(2)
                with col_o1:
                    st.write(f"**A:** {q['option_a']}")
                    st.write(f"**B:** {q['option_b']}")
                with col_o2:
                    st.write(f"**C:** {q['option_c']}")
                    st.write(f"**D:** {q['option_d']}")

                st.write("---")
                st.write(f"👉 **Your Selection:** `{q.get('selected_option') or 'None'}`")
                st.write(f"✅ **Correct Answer:** `{q.get('correct_option')}`")
                if q.get("explanation"):
                    st.info(f"💡 **Explanation:** {q['explanation']}")
