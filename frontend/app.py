import streamlit as st
import config
from components.styles import apply_custom_styles
from components.header import render_header
from api import auth, exams

# Admin views
from admin import (
    dashboard as admin_dashboard,
    students as admin_students,
    question_bank as admin_questions,
    examinations as admin_exams,
    results as admin_results
)

# Student views
from student import (
    dashboard as student_dashboard,
    available_exams as student_available_exams,
    examination as student_examination,
    results as student_results
)

# Page configuration
st.set_page_config(
    page_title=config.APP_TITLE,
    page_icon=config.PAGE_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply unified design system
apply_custom_styles()


def render_login():
    """Renders a sleek, modern dual-role authentication interface."""
    st.write("")
    col_l, col_center, col_r = st.columns([1.8, 5.4, 1.8])

    with col_center:
        st.markdown("""
        <div style="text-align: center; margin-bottom: 24px;">
            <div style="display: inline-flex; align-items: center; justify-content: center; width: 60px; height: 60px; border-radius: 16px; background: linear-gradient(135deg, #1E3A8A, #2563EB); color: white; font-size: 28px; box-shadow: 0 4px 10px rgba(37, 99, 235, 0.3); margin-bottom: 12px;">
                ⚡
            </div>
            <h1 style="color: #0F172A; font-weight: 800; font-size: 32px; margin: 0 0 6px 0; letter-spacing: -0.7px;">ApexExam Portal</h1>
            <p style="color: #64748B; font-size: 15px; margin: 0; font-weight: 500;">Enterprise Online Examination & Question Bank System</p>
        </div>
        """, unsafe_allow_html=True)

        with st.container(border=True):
            tab_login, tab_demo = st.tabs(["🔐 Sign In to Portal", "📋 Demo Credentials"])

            with tab_login:
                with st.form("form_login"):
                    identifier = st.text_input("Username or Email Address", placeholder="e.g. admin or student1")
                    password = st.text_input("Password", type="password", placeholder="Enter your secure password")

                    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
                    submit_btn = st.form_submit_button("🚀 Authenticate & Access Portal", use_container_width=True, type="primary")

                    if submit_btn:
                        if not identifier or not password:
                            st.error("Please enter both username/email and password.")
                        else:
                            with st.spinner("Validating credentials with authentication server..."):
                                success, token_data, err = auth.login(identifier.strip(), password)

                            if success and token_data:
                                # Save session state
                                st.session_state["token"] = token_data["access_token"]
                                st.session_state["role"] = token_data["role"]
                                st.session_state["user_id"] = token_data["user_id"]
                                st.session_state["username"] = token_data["username"]
                                st.session_state["full_name"] = token_data.get("full_name") or token_data["username"]
                                st.session_state["student_id"] = token_data.get("student_id")
                                st.success("Authentication successful! Loading portal...")
                                st.rerun()
                            else:
                                st.error(f"Login failed: {err}")

            with tab_demo:
                st.markdown("""
                <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 14px 16px; margin-bottom: 12px;">
                    <div style="font-size: 12px; font-weight: 700; color: #1E40AF; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 4px;">🏛️ Administrator Access</div>
                    <div style="font-size: 13px; color: #334155;"><b>Username:</b> <code>admin</code> &nbsp;|&nbsp; <b>Password:</b> <code>Admin@12345</code></div>
                </div>

                <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 14px 16px;">
                    <div style="font-size: 12px; font-weight: 700; color: #065F46; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 4px;">🎓 Candidate / Student Access</div>
                    <div style="font-size: 13px; color: #334155; line-height: 1.6;">
                        • <b>Alex Turner:</b> <code>student1</code> / <code>Student@123</code> (Enrolled in all tests)<br>
                        • <b>Sarah Connor:</b> <code>student2</code> / <code>Student@123</code><br>
                        • <b>Rahul Sharma:</b> <code>student3</code> / <code>Student@123</code> (Non-enrolled)
                    </div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("""
        <div style="text-align: center; color: #94A3B8; font-size: 12px; margin-top: 18px;">
            🔒 256-Bit JWT Signed Authentication &nbsp;•&nbsp; Server-Enforced Timeouts &nbsp;•&nbsp; FastAPI + PostgreSQL
        </div>
        """, unsafe_allow_html=True)


def main():
    token = st.session_state.get("token")
    role = st.session_state.get("role")

    if not token or not role:
        render_login()
        return

    # Render Persistent Header
    render_header()

    # ==========================================
    # ROLE: ADMINISTRATOR
    # ==========================================
    if role == "admin":
        st.sidebar.markdown("### 🏛️ Administrator Portal")
        nav_options = [
            "Dashboard",
            "Student Management",
            "Question Bank",
            "Examinations",
            "Results Analytics"
        ]

        # Check if programmatic navigation was requested by child buttons
        if "admin_nav" in st.session_state and st.session_state.admin_nav in nav_options:
            if st.session_state.admin_nav != st.session_state.get("_prev_admin_nav"):
                st.session_state["admin_radio_nav"] = st.session_state.admin_nav

        if "admin_radio_nav" not in st.session_state or st.session_state["admin_radio_nav"] not in nav_options:
            st.session_state["admin_radio_nav"] = "Dashboard"

        selected_nav = st.sidebar.radio("Navigation", nav_options, key="admin_radio_nav")
        st.session_state["_prev_admin_nav"] = selected_nav
        st.session_state.admin_nav = selected_nav

        st.sidebar.divider()
        st.sidebar.caption("Online Examination Portal v1.0.0")

        if selected_nav == "Dashboard":
            admin_dashboard.render()
        elif selected_nav == "Student Management":
            admin_students.render()
        elif selected_nav == "Question Bank":
            admin_questions.render()
        elif selected_nav == "Examinations":
            admin_exams.render()
        elif selected_nav == "Results Analytics":
            admin_results.render()

    # ==========================================
    # ROLE: STUDENT
    # ==========================================
    elif role == "student":
        st.sidebar.markdown("### 🎓 Student Portal")
        student_nav_options = [
            "Dashboard",
            "Available Examinations",
            "Live Examination",
            "My Results"
        ]

        # 1. Automatic Rehydration on F5 or active attempt check
        if not st.session_state.get("active_attempt") and not st.session_state.get("active_exam_id"):
            # Check if there is an in-progress attempt on backend
            ok_av, av_list, _ = exams.get_student_available_exams()
            if ok_av and av_list:
                for ex in av_list:
                    if ex.get("attempt_status") == "in_progress":
                        st.session_state.active_exam_id = ex["id"]
                        st.session_state.student_nav = "Live Examination"
                        break

        # 2. Check if student is actively taking an examination
        is_taking_exam = bool(
            st.session_state.get("active_attempt") or
            (st.session_state.get("active_exam_id") and st.session_state.get("student_nav") == "Live Examination")
        )

        # 3. Synchronize widget key with programmatic session navigation
        if "student_nav" in st.session_state and st.session_state.student_nav in student_nav_options:
            if st.session_state.student_nav != st.session_state.get("_prev_student_nav"):
                st.session_state["student_radio_nav"] = st.session_state.student_nav

        if "student_radio_nav" not in st.session_state or st.session_state["student_radio_nav"] not in student_nav_options:
            st.session_state["student_radio_nav"] = "Dashboard"

        selected_student_nav = st.sidebar.radio("Student Menu", student_nav_options, key="student_radio_nav")
        st.session_state["_prev_student_nav"] = selected_student_nav
        st.session_state.student_nav = selected_student_nav

        if is_taking_exam:
            st.sidebar.divider()
            st.sidebar.warning("🔴 **Live Examination Active**\n\nPlease complete your test before switching views.")
        else:
            st.sidebar.divider()
            st.sidebar.caption("Candidate Session Active")

        if selected_student_nav == "Dashboard":
            student_dashboard.render()
        elif selected_student_nav == "Available Examinations":
            student_available_exams.render()
        elif selected_student_nav == "Live Examination":
            student_examination.render()
        elif selected_student_nav == "My Results":
            student_results.render()

    else:
        st.error(f"Unrecognized user role: '{role}'. Please logout and try again.")


if __name__ == "__main__":
    main()
