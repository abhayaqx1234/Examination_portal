import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from api import results, questions, exams


def render():
    st.title("📊 Administrator Dashboard")
    st.markdown("Overview of portal analytics, candidate activity, and examination health.")

    # Fetch stats
    success, stats, err = results.get_admin_dashboard_stats()
    if not success or not stats:
        st.error(f"Failed to load analytics: {err}")
        stats = {
            "total_students": 0,
            "total_questions": 0,
            "total_examinations": 0,
            "active_examinations": 0,
            "completed_examinations": 0,
            "overall_pass_rate": 0.0
        }

    # Top Metric Cards
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""
        <div class="metric-card metric-card-top-blue">
            <div class="metric-label">Enrolled Students</div>
            <div class="metric-value">{stats.get('total_students', 0)}</div>
            <div class="metric-subtext">Active portal accounts</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="metric-card metric-card-top-green">
            <div class="metric-label">Question Bank Size</div>
            <div class="metric-value">{stats.get('total_questions', 0)}</div>
            <div class="metric-subtext">Taxonomized questions</div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="metric-card metric-card-top-indigo">
            <div class="metric-label">Scheduled Exams</div>
            <div class="metric-value">{stats.get('total_examinations', 0)}</div>
            <div class="metric-subtext">{stats.get('active_examinations', 0)} currently live</div>
        </div>
        """, unsafe_allow_html=True)
    with c4:
        st.markdown(f"""
        <div class="metric-card metric-card-top-amber">
            <div class="metric-label">Pass Rate</div>
            <div class="metric-value">{stats.get('overall_pass_rate', 0.0)}%</div>
            <div class="metric-subtext">Cumulative average</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.write("")

    # Visual Analytics Row
    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("📈 Examination Pass vs Fail Ratio")
        completed = stats.get('completed_examinations', 0)
        pass_rate = stats.get('overall_pass_rate', 0.0)
        
        if completed > 0:
            passed = round((pass_rate / 100.0) * completed)
            failed = completed - passed
            fig_pie = go.Figure(data=[go.Pie(
                labels=['Passed', 'Failed'],
                values=[passed, failed],
                hole=.4,
                marker=dict(colors=['#10B981', '#EF4444'])
            )])
            fig_pie.update_layout(
                margin=dict(t=20, b=20, l=20, r=20),
                height=300,
                legend=dict(orientation="h", yanchor="bottom", y=-0.1, xanchor="center", x=0.5)
            )
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("No examination attempts completed yet. Data will appear once students submit exams.")

    with col_right:
        st.subheader("📚 Question Bank by Difficulty")
        # Fetch question difficulty counts
        q_success, q_data, _ = questions.get_questions(limit=100)
        if q_success and q_data and q_data.get("questions"):
            q_list = q_data["questions"]
            df_q = pd.DataFrame(q_list)
            if not df_q.empty and "difficulty" in df_q.columns:
                diff_counts = df_q["difficulty"].value_counts().reset_index()
                diff_counts.columns = ["Difficulty", "Count"]
                color_map = {"easy": "#10B981", "medium": "#F59E0B", "hard": "#EF4444"}
                fig_bar = px.bar(
                    diff_counts,
                    x="Difficulty",
                    y="Count",
                    color="Difficulty",
                    color_discrete_map=color_map,
                    text="Count"
                )
                fig_bar.update_layout(
                    margin=dict(t=20, b=20, l=20, r=20),
                    height=300,
                    showlegend=False
                )
                st.plotly_chart(fig_bar, use_container_width=True)
            else:
                st.info("No difficulty distribution available.")
        else:
            st.info("Question bank is empty. Add questions to view the distribution.")

    st.write("")
    st.subheader("⚡ Quick Management Actions")
    qa1, qa2, qa3 = st.columns(3)
    with qa1:
        if st.button("➕ Add New Student", use_container_width=True):
            st.session_state.admin_nav = "Student Management"
            st.rerun()
    with qa2:
        if st.button("📝 Create New Question", use_container_width=True):
            st.session_state.admin_nav = "Question Bank"
            st.rerun()
    with qa3:
        if st.button("🚀 Schedule New Examination", use_container_width=True):
            st.session_state.admin_nav = "Examinations"
            st.rerun()
