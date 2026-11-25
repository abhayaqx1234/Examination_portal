import streamlit as st
import pandas as pd
from api import questions


def render():
    st.title("📚 Question Bank Management")
    st.markdown("Create, edit, organize, and categorize examination questions.")

    tab_browse, tab_add, tab_online, tab_taxonomies = st.tabs([
        "🔍 Question Bank", "➕ Add New MCQ", "🌐 Online Bank Importer", "🏷️ Subjects & Categories"
    ])

    # Fetch categories & subjects for reuse across tabs
    cat_ok, categories_list, _ = questions.get_categories()
    categories_list = categories_list or []
    cat_map = {c["name"]: c["id"] for c in categories_list}

    sub_ok, subjects_list, _ = questions.get_subjects()
    subjects_list = subjects_list or []
    sub_map = {f"{s['name']} ({s['code']})": s["id"] for s in subjects_list}

    top_ok, top_res, _ = questions.get_topics()
    topics_list = top_res.get("topics", []) if (top_ok and top_res) else []
    top_map = {f"{t['name']} [{t.get('subject_name') or 'Sub'}]": t["id"] for t in topics_list}

    # TAB 1: ADD QUESTION
    with tab_add:
        st.subheader("Create Multiple Choice Question")
        if not subjects_list:
            st.warning("⚠️ No subjects found! Please create at least one subject in the 'Subjects & Categories' tab before adding questions.")
        else:
            with st.form("form_create_question", clear_on_submit=True):
                c1, c2 = st.columns(2)
                with c1:
                    chosen_sub = st.selectbox("Subject *", list(sub_map.keys()))
                    chosen_sub_id = sub_map[chosen_sub]
                    sub_topics = [t for t in topics_list if t["subject_id"] == chosen_sub_id]
                    sub_top_map = {"None": None}
                    for st_item in sub_topics:
                        sub_top_map[st_item["name"]] = st_item["id"]

                    chosen_top_name = st.selectbox("Topic (under selected subject)", list(sub_top_map.keys()))
                    chosen_cat = st.selectbox("Category (optional)", ["None"] + list(cat_map.keys()))
                    diff = st.selectbox("Difficulty Level *", ["easy", "medium", "hard"], index=1)
                with c2:
                    marks = st.number_input("Positive Marks *", min_value=0.25, max_value=50.0, value=1.0, step=0.25)
                    negative_marks = st.number_input("Negative Marks (Penalty)", min_value=0.0, max_value=25.0, value=0.0, step=0.25)

                q_text = st.text_area("Question Statement *", placeholder="Enter the complete question statement...", height=100)

                op1, op2 = st.columns(2)
                with op1:
                    opt_a = st.text_input("Option A *", placeholder="First choice")
                    opt_b = st.text_input("Option B *", placeholder="Second choice")
                with op2:
                    opt_c = st.text_input("Option C *", placeholder="Third choice")
                    opt_d = st.text_input("Option D *", placeholder="Fourth choice")

                correct_opt = st.selectbox("Correct Answer Option *", ["A", "B", "C", "D"])
                explanation = st.text_area("Answer Explanation / Solution (Optional)", placeholder="Detailed solution to show candidates after results release...")

                submit_q = st.form_submit_button("💾 Save Question to Bank", use_container_width=True)
                if submit_q:
                    if not q_text or not opt_a or not opt_b or not opt_c or not opt_d:
                        st.error("Please provide the question statement and all four options (A, B, C, D).")
                    else:
                        payload = {
                            "subject_id": chosen_sub_id,
                            "topic_id": sub_top_map[chosen_top_name],
                            "category_id": cat_map[chosen_cat] if chosen_cat != "None" else None,
                            "question_text": q_text.strip(),
                            "option_a": opt_a.strip(),
                            "option_b": opt_b.strip(),
                            "option_c": opt_c.strip(),
                            "option_d": opt_d.strip(),
                            "correct_option": correct_opt,
                            "marks": marks,
                            "negative_marks": negative_marks,
                            "difficulty": diff,
                            "explanation": explanation.strip() if explanation else None
                        }
                        ok, _, err = questions.create_question(payload)
                        if ok:
                            st.success("Question created and indexed successfully!")
                            st.rerun()
                        else:
                            st.error(f"Failed to create question: {err}")

    # TAB 2: BROWSE QUESTIONS
    with tab_browse:
        f_col1, f_col2, f_col3, f_col4, f_col5 = st.columns([3, 2, 2, 2, 3])
        with f_col1:
            filter_sub = st.selectbox("Filter Subject", ["All Subjects"] + list(sub_map.keys()))
        with f_col2:
            filter_cat = st.selectbox("Filter Category", ["All Categories"] + list(cat_map.keys()))
        with f_col3:
            filtered_sub_id = sub_map.get(filter_sub) if filter_sub != "All Subjects" else None
            rel_topics = [t for t in topics_list if (t["subject_id"] == filtered_sub_id)] if filtered_sub_id else topics_list
            rel_top_map = {"All Topics": None}
            for rt in rel_topics:
                rel_top_map[rt["name"]] = rt["id"]
            filter_top = st.selectbox("Filter Topic", list(rel_top_map.keys()))
        with f_col4:
            filter_diff = st.selectbox("Difficulty", ["All", "easy", "medium", "hard"])
        with f_col5:
            search_kw = st.text_input("Search Questions", placeholder="Keywords in question text...")

        sub_id = sub_map.get(filter_sub) if filter_sub != "All Subjects" else None
        cat_id = cat_map.get(filter_cat) if filter_cat != "All Categories" else None
        top_id = rel_top_map.get(filter_top)
        diff_val = filter_diff if filter_diff != "All" else None

        ok, q_res, err = questions.get_questions(
            subject_id=sub_id,
            topic_id=top_id,
            category_id=cat_id,
            difficulty=diff_val,
            search=search_kw if search_kw else None,
            limit=100
        )

        if not ok or not q_res:
            st.error(f"Error fetching questions: {err}")
            return

        q_list = q_res.get("questions", [])
        total_q = q_res.get("total", 0)

        st.caption(f"Showing {len(q_list)} of {total_q} questions in the bank.")

        if not q_list:
            st.info("No questions found matching your filter criteria.")
            return

        for q in q_list:
            diff_badge_class = "badge-success" if q["difficulty"] == "easy" else ("badge-warning" if q["difficulty"] == "medium" else "badge-danger")
            top_tag = f" | {q['topic_name']}" if q.get("topic_name") else ""
            with st.expander(f"Q#{q['id']} [{q['subject_name'] or 'General'}{top_tag}] {q['question_text'][:80]}..."):
                st.markdown(f"**Full Statement:**\n> {q['question_text']}")
                c_a, c_b = st.columns(2)
                with c_a:
                    st.write(f"**A:** {q['option_a']}")
                    st.write(f"**B:** {q['option_b']}")
                with c_b:
                    st.write(f"**C:** {q['option_c']}")
                    st.write(f"**D:** {q['option_d']}")

                st.markdown(
                    f"**Correct Option:** `{q['correct_option']}` &nbsp; | &nbsp; "
                    f"**Marks:** `+{q['marks']}` &nbsp; | &nbsp; "
                    f"**Negative Penalty:** `-{q['negative_marks']}` &nbsp; | &nbsp; "
                    f"**Difficulty:** <span class='badge {diff_badge_class}'>{q['difficulty'].upper()}</span>",
                    unsafe_allow_html=True
                )
                if q.get("explanation"):
                    st.caption(f"💡 Explanation: {q['explanation']}")

                del_col, _ = st.columns([2, 8])
                with del_col:
                    if st.button(f"🗑️ Delete Question #{q['id']}", key=f"del_q_{q['id']}"):
                        d_ok, _, d_err = questions.delete_question(q['id'])
                        if d_ok:
                            st.success(f"Question #{q['id']} deleted.")
                            st.rerun()
                        else:
                            st.error(f"Delete failed: {d_err}")

    # TAB 3: ONLINE QUESTION BANK IMPORTER
    with tab_online:
        st.subheader("🌐 Import Questions from ExamSIDE (Live Online Bank)")
        st.markdown("Instantly fetch, parse, and import verified competitive MCQs with solutions directly into your question bank without visiting the site.")

        if not subjects_list:
            st.warning("Please create at least one subject in the 'Subjects & Categories' tab before importing.")
        else:
            presets = {
                "Operating Systems - Deadlocks": "/past-years/gate/gate-cse/operating-systems/deadlocks",
                "Operating Systems - CPU Scheduling": "/past-years/gate/gate-cse/operating-systems/process-concepts-and-cpu-scheduling",
                "Operating Systems - Memory Management": "/past-years/gate/gate-cse/operating-systems/memory-management",
                "Operating Systems - Concurrency & Synchronization": "/past-years/gate/gate-cse/operating-systems/synchronization-and-concurrency",
                "Databases - Relational Model & SQL": "/past-years/gate/gate-cse/database-management-system/relational-model-and-algebra-and-calculus-and-sql",
                "Databases - Normalization & Normal Forms": "/past-years/gate/gate-cse/database-management-system/functional-dependencies-and-normal-forms",
                "Databases - Transactions & Concurrency": "/past-years/gate/gate-cse/database-management-system/transactions-and-concurrency-control",
                "Data Structures - Trees & Binary Search Trees": "/past-years/gate/gate-cse/data-structures/trees",
                "Data Structures - Arrays, Stacks & Queues": "/past-years/gate/gate-cse/data-structures/arrays-stacks-and-queues",
                "Algorithms - Asymptotic Analysis & Recurrences": "/past-years/gate/gate-cse/algorithms/asymptotic-analysis-and-recurrence-relations",
                "Algorithms - Graph Algorithms": "/past-years/gate/gate-cse/algorithms/graph-algorithms",
                "Computer Networks - IP Addressing & Routing": "/past-years/gate/gate-cse/computer-networks/network-layer-and-routing",
                "Computer Networks - Transport Layer (TCP/UDP)": "/past-years/gate/gate-cse/computer-networks/transport-layer",
                "Theory of Computation - Regular Expressions & Automata": "/past-years/gate/gate-cse/theory-of-computation/finite-automata-and-regular-language",
                "General Aptitude - Quantitative Aptitude": "/past-years/gate/gate-cse/general-aptitude/quantitative-aptitude",
                "Custom URL / Path": "custom"
            }

            c_top1, c_top2 = st.columns(2)
            with c_top1:
                target_sub = st.selectbox("Select Target Subject in Portal *", list(sub_map.keys()), key="online_target_sub")
                selected_preset = st.selectbox("Choose ExamSIDE Curated Topic *", list(presets.keys()), key="online_preset")
            with c_top2:
                max_q = st.slider("Number of Questions to Fetch", min_value=1, max_value=20, value=5)

            custom_path = None
            if presets[selected_preset] == "custom":
                custom_path = st.text_input("Enter ExamSIDE Topic URL or Path", placeholder="e.g. https://questions.examside.com/past-years/gate/gate-cse/compiler-design/parsing")

            final_path = custom_path if (presets[selected_preset] == "custom" and custom_path) else presets[selected_preset]

            if st.button("🚀 Fetch & Import Questions Directly", type="primary", use_container_width=True):
                if not final_path or final_path == "custom":
                    st.error("Please enter a valid topic URL or path.")
                else:
                    with st.spinner(f"Connecting to ExamSIDE, parsing MCQs and saving to {target_sub}..."):
                        s_id = sub_map[target_sub]
                        ok, res, err = questions.import_online_questions(s_id, final_path, max_q)

                    if ok and res:
                        count = res.get("imported_count", 0)
                        if count > 0:
                            st.success(f"🎉 Successfully imported {count} verified questions into {target_sub}!")
                            imported_list = res.get("questions", [])
                            if imported_list:
                                st.write("**Imported Questions Preview:**")
                                st.dataframe(pd.DataFrame(imported_list), use_container_width=True, hide_index=True)
                            st.rerun()
                        else:
                            st.info("No new questions were imported (they may already exist in your question bank or have no 4-option MCQs on that topic page).")
                    else:
                        st.error(f"Import failed: {err}")

    # TAB 4: TAXONOMIES: SUBJECTS, TOPICS & CATEGORIES
    with tab_taxonomies:
        c_sub, c_top, c_cat = st.columns(3)
        with c_sub:
            st.subheader("Academic Subjects")
            with st.form("form_add_subject", clear_on_submit=True):
                sub_name = st.text_input("Subject Name *", placeholder="e.g. Data Structures")
                sub_code = st.text_input("Subject Code *", placeholder="e.g. CS-201")
                sub_cat = st.selectbox("Assign Category", ["None"] + list(cat_map.keys()))
                sub_desc = st.text_area("Description", placeholder="Optional brief syllabus notes...")
                if st.form_submit_button("➕ Add Subject"):
                    if not sub_name or not sub_code:
                        st.error("Name and Code are mandatory.")
                    else:
                        ok, _, err = questions.create_subject({
                            "name": sub_name.strip(),
                            "code": sub_code.strip(),
                            "category_id": cat_map[sub_cat] if sub_cat != "None" else None,
                            "description": sub_desc.strip() if sub_desc else None
                        })
                        if ok:
                            st.success(f"Subject '{sub_name}' added!")
                            st.rerun()
                        else:
                            st.error(f"Failed: {err}")

            st.write("**Existing Subjects:**")
            if subjects_list:
                df_sub = pd.DataFrame(subjects_list)[["code", "name", "category_name"]]
                df_sub.columns = ["Code", "Subject Name", "Category"]
                st.dataframe(df_sub, use_container_width=True, hide_index=True)

        with c_top:
            st.subheader("Subject Topics")
            with st.form("form_add_topic", clear_on_submit=True):
                t_sub = st.selectbox("Parent Subject *", list(sub_map.keys()))
                t_name = st.text_input("Topic Name *", placeholder="e.g. Deadlocks & Concurrency")
                t_code = st.text_input("Topic Code", placeholder="e.g. OS-TOP-01")
                t_desc = st.text_area("Topic Summary", placeholder="Optional notes...")
                if st.form_submit_button("➕ Add Topic"):
                    if not t_name:
                        st.error("Topic name is required.")
                    else:
                        ok, _, err = questions.create_topic({
                            "subject_id": sub_map[t_sub],
                            "name": t_name.strip(),
                            "code": t_code.strip() if t_code else None,
                            "description": t_desc.strip() if t_desc else None
                        })
                        if ok:
                            st.success(f"Topic '{t_name}' created under {t_sub}!")
                            st.rerun()
                        else:
                            st.error(f"Failed: {err}")

            st.write("**Existing Topics:**")
            if topics_list:
                df_top = pd.DataFrame(topics_list)[["name", "subject_name", "code"]]
                df_top.columns = ["Topic Name", "Subject", "Code"]
                st.dataframe(df_top, use_container_width=True, hide_index=True)

        with c_cat:
            st.subheader("Taxonomy Categories")
            with st.form("form_add_category", clear_on_submit=True):
                cat_name = st.text_input("Category Name *", placeholder="e.g. Computer Science")
                cat_desc = st.text_area("Category Description", placeholder="e.g. Engineering & IT core streams")
                if st.form_submit_button("➕ Add Category"):
                    if not cat_name:
                        st.error("Category name is required.")
                    else:
                        ok, _, err = questions.create_category({
                            "name": cat_name.strip(),
                            "description": cat_desc.strip() if cat_desc else None
                        })
                        if ok:
                            st.success(f"Category '{cat_name}' created!")
                            st.rerun()
                        else:
                            st.error(f"Failed: {err}")

            st.write("**Existing Categories:**")
            if categories_list:
                df_cat = pd.DataFrame(categories_list)[["name", "description"]]
                df_cat.columns = ["Category Name", "Description"]
                st.dataframe(df_cat, use_container_width=True, hide_index=True)
