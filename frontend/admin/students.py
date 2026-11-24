import streamlit as st
import pandas as pd
from api import students


def render():
    st.title("👥 Student Management")
    st.markdown("Register, search, monitor, and update candidate accounts.")

    # Tab layout: Browse Students / Register New Student
    tab_list, tab_add = st.tabs(["📋 Registered Students", "➕ Register New Student"])

    with tab_add:
        st.subheader("Enroll New Student")
        with st.form("form_create_student", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                full_name = st.text_input("Full Name *", placeholder="e.g. John Doe")
                student_id = st.text_input("Student ID / Roll No *", placeholder="e.g. CS-2026-042")
                email = st.text_input("Email Address *", placeholder="e.g. student@college.edu")
            with c2:
                username = st.text_input("Username *", placeholder="e.g. jdoe26")
                password = st.text_input("Initial Password *", type="password", placeholder="Minimum 6 characters")
                department = st.text_input("Department / Major", placeholder="e.g. Computer Science")
                phone = st.text_input("Phone Number", placeholder="e.g. 9876543210")

            submitted = st.form_submit_button("✅ Register Student", use_container_width=True)
            if submitted:
                if not full_name or not student_id or not email or not username or not password:
                    st.error("Please fill in all mandatory fields (*).")
                else:
                    payload = {
                        "full_name": full_name.strip(),
                        "student_id": student_id.strip(),
                        "email": email.strip(),
                        "username": username.strip(),
                        "password": password,
                        "department": department.strip() if department else None,
                        "phone": phone.strip() if phone else None
                    }
                    success, res, err = students.create_student(payload)
                    if success:
                        st.success(f"Student **{full_name}** ({student_id}) enrolled successfully!")
                        st.rerun()
                    else:
                        st.error(f"Failed to register student: {err}")

    with tab_list:
        # Search & Filter controls
        fc1, fc2, fc3 = st.columns([5, 3, 2])
        with fc1:
            search_query = st.text_input("🔍 Search candidates", placeholder="Search by name, roll no, email, department...")
        with fc2:
            status_filter = st.selectbox("Account Status", ["All", "Active Only", "Inactive Only"])
        with fc3:
            st.write("")
            st.write("")
            refresh = st.button("🔄 Refresh List", use_container_width=True)

        is_active_val = None
        if status_filter == "Active Only":
            is_active_val = True
        elif status_filter == "Inactive Only":
            is_active_val = False

        success, data, err = students.get_students(
            search=search_query if search_query else None,
            is_active=is_active_val,
            limit=100
        )

        if not success or not data:
            st.error(f"Error loading student directory: {err}")
            return

        student_list = data.get("students", [])
        total = data.get("total", 0)

        st.caption(f"Showing {len(student_list)} of {total} registered students.")

        if not student_list:
            st.info("No student records found matching the query.")
            return

        # Render Table
        df = pd.DataFrame(student_list)
        display_cols = ["student_id", "full_name", "username", "email", "department", "is_active", "created_at"]
        clean_df = df[[c for c in display_cols if c in df.columns]].copy()
        clean_df.columns = ["Roll No", "Full Name", "Username", "Email", "Department", "Active", "Registered On"]
        st.dataframe(clean_df, use_container_width=True, hide_index=True)

        st.divider()
        st.subheader("⚙️ Manage Selected Candidate")
        student_options = {f"{s['full_name']} ({s['student_id']})": s for s in student_list}
        selected_label = st.selectbox("Select Student to Update", list(student_options.keys()))

        if selected_label:
            selected_student = student_options[selected_label]
            with st.expander(f"Edit details for {selected_student['full_name']}", expanded=True):
                ec1, ec2 = st.columns(2)
                with ec1:
                    edit_name = st.text_input("Full Name", value=selected_student['full_name'], key="edit_name")
                    edit_dept = st.text_input("Department", value=selected_student.get('department') or "", key="edit_dept")
                    edit_phone = st.text_input("Phone", value=selected_student.get('phone') or "", key="edit_phone")
                with ec2:
                    edit_email = st.text_input("Email", value=selected_student['email'], key="edit_email")
                    edit_active = st.checkbox("Account Active", value=selected_student['is_active'], key="edit_active")
                    edit_pass = st.text_input("Reset Password (optional)", type="password", key="edit_pass", placeholder="Leave blank to keep current")

                b_col1, b_col2 = st.columns(2)
                with b_col1:
                    if st.button("💾 Save Profile Updates", use_container_width=True):
                        update_payload = {
                            "full_name": edit_name.strip(),
                            "department": edit_dept.strip() if edit_dept else None,
                            "phone": edit_phone.strip() if edit_phone else None,
                            "email": edit_email.strip(),
                            "is_active": edit_active
                        }
                        if edit_pass and len(edit_pass) >= 6:
                            update_payload["password"] = edit_pass

                        up_ok, _, up_err = students.update_student(selected_student['id'], update_payload)
                        if up_ok:
                            st.success("Candidate record updated successfully!")
                            st.rerun()
                        else:
                            st.error(f"Update failed: {up_err}")
                with b_col2:
                    if st.button("🚫 Deactivate Account", use_container_width=True, type="secondary"):
                        del_ok, _, del_err = students.delete_student(selected_student['id'], hard_delete=False)
                        if del_ok:
                            st.warning(f"Candidate {selected_student['full_name']} deactivated.")
                            st.rerun()
                        else:
                            st.error(f"Failed to deactivate: {del_err}")
