from datetime import datetime, timezone, timedelta
import streamlit as st
import pandas as pd
from api import exams, questions, students


def render():
    st.title("📝 Examination Management")
    st.markdown("Create, schedule, configure, and publish online examinations.")

    tab_list, tab_create = st.tabs(["📋 All Examinations", "➕ Create New Examination"])

    # Fetch subjects and categories
    _, categories_list, _ = questions.get_categories()
    categories_list = categories_list or []
    cat_map = {c["name"]: c["id"] for c in categories_list}

    _, subjects_list, _ = questions.get_subjects()
    subjects_list = subjects_list or []
    sub_map = {f"{s['name']} ({s['code']})": s["id"] for s in subjects_list}

    # Fetch students for assignment
    _, std_data, _ = students.get_students(limit=200)
    all_students = std_data.get("students", []) if std_data else []
    student_selector_map = {f"{s['full_name']} ({s['student_id']}) - {s['username']}": s["id"] for s in all_students}

    # Fetch question bank
    _, q_data, _ = questions.get_questions(limit=200)
    all_questions = q_data.get("questions", []) if q_data else []
    q_selector_map = {f"Q#{q['id']} [{q['subject_name'] or 'Gen'}] {q['question_text'][:60]}... (+{q['marks']} marks)": q for q in all_questions}

    # TAB 1: CREATE EXAM
    with tab_create:
        st.subheader("Configure New Examination")
        with st.form("form_create_exam"):
            c1, c2 = st.columns(2)
            with c1:
                title = st.text_input("Examination Title *", placeholder="e.g. End Semester Exam 2026")
                code = st.text_input("Exam Code *", placeholder="e.g. CS-FINAL-2026")
                chosen_sub = st.selectbox("Subject", ["None"] + list(sub_map.keys()))
                chosen_cat = st.selectbox("Category", ["None"] + list(cat_map.keys()))
                description = st.text_area("Description / Instructions", placeholder="Exam instructions for candidates...")
            with c2:
                duration = st.number_input("Duration (Minutes) *", min_value=5, max_value=360, value=60, step=5)
                pass_pct = st.number_input("Pass Percentage (%) *", min_value=1.0, max_value=100.0, value=40.0, step=1.0)
                
                # Scheduling dates
                col_d1, col_t1 = st.columns(2)
                with col_d1:
                    start_date = st.date_input("Start Date", value=datetime.now().date())
                with col_t1:
                    start_time = st.time_input("Start Time", value=datetime.now().time())

                col_d2, col_t2 = st.columns(2)
                with col_d2:
                    end_date = st.date_input("End Date", value=(datetime.now() + timedelta(days=7)).date())
                with col_t2:
                    end_time = st.time_input("End Time", value=datetime.now().time())

                release_policy = st.selectbox(
                    "Result Release Policy",
                    ["immediate", "after_exam_end", "manual"],
                    format_func=lambda x: {
                        "immediate": "Immediate (instant score upon submit)",
                        "after_exam_end": "After Exam End (when test window closes)",
                        "manual": "Manual (following admin review)"
                    }[x]
                )
                shuffle = st.checkbox("Shuffle Questions for each candidate", value=True)
                is_priv = st.checkbox("Private Exam (Enrolled / Assigned Candidates Only)", value=False, help="When checked, only students explicitly enrolled in the Assignments tab can see and attempt this exam.")

            st.write("---")
            st.subheader("Select Questions from Bank")
            if not all_questions:
                st.warning("No questions available in the question bank. Add questions first!")
                selected_q_keys = []
            else:
                selected_q_keys = st.multiselect(
                    "Choose Questions to include in this exam *",
                    options=list(q_selector_map.keys()),
                    help="Select multiple questions to build this examination test paper."
                )

                if selected_q_keys:
                    total_calc_marks = sum(q_selector_map[k]["marks"] for k in selected_q_keys)
                    st.info(f"Selected **{len(selected_q_keys)} questions** | Total Exam Marks: **{total_calc_marks:.2f}**")

            submitted_exam = st.form_submit_button("🚀 Create Examination", use_container_width=True)
            if submitted_exam:
                if not title or not code or not selected_q_keys:
                    st.error("Please fill title, code, and select at least one question.")
                else:
                    dt_start = datetime.combine(start_date, start_time).replace(tzinfo=timezone.utc)
                    dt_end = datetime.combine(end_date, end_time).replace(tzinfo=timezone.utc)

                    if dt_end <= dt_start:
                        st.error("End date and time must be strictly after Start date and time.")
                    else:
                        q_ids = [q_selector_map[k]["id"] for k in selected_q_keys]
                        payload = {
                            "title": title.strip(),
                            "code": code.strip(),
                            "description": description.strip() if description else None,
                            "subject_id": sub_map[chosen_sub] if chosen_sub != "None" else None,
                            "category_id": cat_map[chosen_cat] if chosen_cat != "None" else None,
                            "duration_minutes": duration,
                            "pass_percentage": pass_pct,
                            "start_time": dt_start.isoformat(),
                            "end_time": dt_end.isoformat(),
                            "is_assigned_only": is_priv,
                            "shuffle_questions": shuffle,
                            "result_release_policy": release_policy,
                            "question_ids": q_ids
                        }
                        ok, res, err = exams.create_examination(payload)
                        if ok:
                            st.success(f"Examination '{title}' created successfully! You can publish it in the 'All Examinations' tab.")
                            st.rerun()
                        else:
                            st.error(f"Failed to create examination: {err}")

    # TAB 2: LIST EXAMS
    with tab_list:
        ok, res, err = exams.get_examinations(limit=100)
        if not ok or not res:
            st.error(f"Error loading examinations: {err}")
            return

        exam_list = res.get("examinations", [])
        total = res.get("total", 0)

        st.caption(f"Showing {len(exam_list)} examinations.")

        if not exam_list:
            st.info("No examinations created yet. Use the 'Create New Examination' tab to schedule one.")
            return

        for exam_item in exam_list:
            is_pub = exam_item["is_published"]
            status_badge = "<span class='badge badge-success'>PUBLISHED</span>" if is_pub else "<span class='badge badge-warning'>DRAFT</span>"
            priv_badge = "<span class='badge badge-danger'>🔒 ENROLLED ONLY</span>" if exam_item.get("is_assigned_only") else "<span class='badge badge-info'>🌐 PUBLIC</span>"
            
            with st.expander(f"{exam_item['title']} ({exam_item['code']}) — {exam_item['duration_minutes']} Mins"):
                st.markdown(f"**Status:** {status_badge} &nbsp; {priv_badge}", unsafe_allow_html=True)
                st.write(f"**Subject:** {exam_item['subject_name'] or 'All'} &nbsp; | &nbsp; **Category:** {exam_item['category_name'] or 'General'}")
                st.write(f"**Schedule Window:** `{exam_item['start_time'][:16].replace('T', ' ')}` to `{exam_item['end_time'][:16].replace('T', ' ')} UTC`")
                st.write(f"**Questions:** {exam_item['question_count']} &nbsp; | &nbsp; **Total Marks:** {exam_item['total_marks']} &nbsp; | &nbsp; **Pass Criteria:** {exam_item['pass_percentage']}%")
                if exam_item.get("description"):
                    st.markdown(f"> {exam_item['description']}")

                b_col1, b_col2, b_col3 = st.columns([3, 3, 4])
                with b_col1:
                    if not is_pub:
                        if st.button("📢 Publish Exam", key=f"pub_{exam_item['id']}", use_container_width=True):
                            p_ok, _, p_err = exams.publish_examination(exam_item['id'])
                            if p_ok:
                                st.success("Examination published! Students can now attempt it within the schedule window.")
                                st.rerun()
                            else:
                                st.error(f"Publish failed: {p_err}")
                    else:
                        st.caption("✅ Published & Active for Students")

                with b_col2:
                    if st.button("📊 View Results", key=f"res_{exam_item['id']}", use_container_width=True):
                        st.session_state.admin_selected_exam_results = exam_item['id']
                        st.session_state.admin_nav = "Results Analytics"
                        st.rerun()

                with b_col3:
                    if st.button("🗑️ Delete / Deactivate", key=f"del_ex_{exam_item['id']}", use_container_width=True):
                        d_ok, _, d_err = exams.delete_examination(exam_item['id'])
                        if d_ok:
                            st.warning(f"Exam '{exam_item['title']}' removed/deactivated.")
                            st.rerun()
                        else:
                            st.error(f"Action failed: {d_err}")

                # Student Enrollments / Assignments Section
                with st.expander(f"👥 Manage Candidate Enrollments (Exam #{exam_item['id']})"):
                    st.write("Enroll specific candidates who are permitted to attempt this examination.")
                    
                    # Fetch current assignments
                    a_ok, a_list, a_err = exams.get_exam_assignments(exam_item['id'])
                    enrolled_students = a_list or []

                    if enrolled_students:
                        st.write(f"**Currently Enrolled ({len(enrolled_students)} candidates):**")
                        df_enroll = pd.DataFrame(enrolled_students)[["student_id_code", "student_name", "student_email", "assigned_at"]]
                        df_enroll.columns = ["Roll No / ID", "Candidate Name", "Email", "Enrolled At"]
                        st.dataframe(df_enroll, use_container_width=True, hide_index=True)
                    else:
                        st.info("No candidates enrolled yet. If the exam is marked 'Private / Enrolled Only', candidates will not be able to access it until enrolled here.")

                    # Add new enrollment form
                    with st.form(f"form_enroll_{exam_item['id']}", clear_on_submit=True):
                        assigned_ids = [s["student_id"] for s in enrolled_students]
                        available_to_enroll = {k: v for k, v in student_selector_map.items() if v not in assigned_ids}
                        
                        selected_candidates = st.multiselect(
                            "Select Candidates to Enroll",
                            options=list(available_to_enroll.keys()),
                            placeholder="Choose one or more students..."
                        )
                        if st.form_submit_button("➕ Enroll Selected Candidates"):
                            if not selected_candidates:
                                st.error("Please select at least one candidate to enroll.")
                            else:
                                target_sids = [available_to_enroll[k] for k in selected_candidates]
                                en_ok, _, en_err = exams.assign_students_to_exam(exam_item['id'], target_sids)
                                if en_ok:
                                    st.success(f"Enrolled {len(target_sids)} candidate(s) successfully!")
                                    st.rerun()
                                else:
                                    st.error(f"Enrollment failed: {en_err}")
