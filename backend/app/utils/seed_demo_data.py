from datetime import datetime, timezone, timedelta
from app.database import SessionLocal
from app.models.user import User
from app.models.student import Student
from app.models.category import Category
from app.models.subject import Subject
from app.models.question import Question
from app.models.examination import Examination, ExaminationQuestion
from app.utils.security import hash_password


def seed_all():
    db = SessionLocal()
    try:
        print("🌱 Seeding Demo Data for College Minor Project Demonstration...")

        # 1. Categories
        cat_cs = db.query(Category).filter(Category.name == "Computer Science & Engineering").first()
        if not cat_cs:
            cat_cs = Category(name="Computer Science & Engineering", description="Core Computing Subjects")
            db.add(cat_cs)
            db.flush()

        cat_apt = db.query(Category).filter(Category.name == "General Aptitude").first()
        if not cat_apt:
            cat_apt = Category(name="General Aptitude", description="Logical Reasoning and Quantitative Analysis")
            db.add(cat_apt)
            db.flush()

        # 2. Subjects
        sub_os = db.query(Subject).filter(Subject.code == "CS-301").first()
        if not sub_os:
            sub_os = Subject(name="Operating Systems", code="CS-301", category_id=cat_cs.id, description="Processes, Memory, Storage")
            db.add(sub_os)
            db.flush()

        sub_db = db.query(Subject).filter(Subject.code == "CS-302").first()
        if not sub_db:
            sub_db = Subject(name="Database Management Systems", code="CS-302", category_id=cat_cs.id, description="RDBMS, SQL, Transactions")
            db.add(sub_db)
            db.flush()

        sub_algo = db.query(Subject).filter(Subject.code == "CS-201").first()
        if not sub_algo:
            sub_algo = Subject(name="Data Structures & Algorithms", code="CS-201", category_id=cat_cs.id, description="Arrays, Trees, Graphs, Sorting")
            db.add(sub_algo)
            db.flush()

        # 3. Sample Students
        s1_user = db.query(User).filter(User.username == "student1").first()
        if not s1_user:
            s1_user = User(
                username="student1",
                email="alex.turner@college.edu",
                hashed_password=hash_password("Student@123"),
                role="student",
                is_active=True
            )
            db.add(s1_user)
            db.flush()
            s1_prof = Student(
                user_id=s1_user.id,
                student_id="CS-2026-001",
                full_name="Alex Turner",
                department="Computer Science",
                phone="9876543210"
            )
            db.add(s1_prof)

        s2_user = db.query(User).filter(User.username == "student2").first()
        if not s2_user:
            s2_user = User(
                username="student2",
                email="sarah.connor@college.edu",
                hashed_password=hash_password("Student@123"),
                role="student",
                is_active=True
            )
            db.add(s2_user)
            db.flush()
            s2_prof = Student(
                user_id=s2_user.id,
                student_id="CS-2026-002",
                full_name="Sarah Connor",
                department="Information Technology",
                phone="9812345678"
            )
            db.add(s2_prof)

        # 4. Questions
        questions_data = [
            # OS Questions
            {
                "subject_id": sub_os.id,
                "category_id": cat_cs.id,
                "question_text": "Which of the following is NOT one of Coffman's four conditions for deadlock?",
                "option_a": "Mutual Exclusion",
                "option_b": "Hold and Wait",
                "option_c": "Preemption Allowed",
                "option_d": "Circular Wait",
                "correct_option": "C",
                "marks": 2.0,
                "negative_marks": 0.5,
                "difficulty": "medium",
                "explanation": "No preemption is a deadlock condition. If preemption is allowed, deadlock cannot occur."
            },
            {
                "subject_id": sub_os.id,
                "category_id": cat_cs.id,
                "question_text": "What is the primary role of the Translation Lookaside Buffer (TLB)?",
                "option_a": "To cache page table translations for rapid virtual-to-physical address mapping",
                "option_b": "To manage disk block allocations in ext4 filesystem",
                "option_c": "To schedule threads between CPU cores",
                "option_d": "To buffer network packets before socket processing",
                "correct_option": "A",
                "marks": 2.0,
                "negative_marks": 0.5,
                "difficulty": "medium",
                "explanation": "A TLB is an associative memory cache storing recent page-table translations to avoid double memory access."
            },
            {
                "subject_id": sub_os.id,
                "category_id": cat_cs.id,
                "question_text": "Which scheduling algorithm is provably optimal in terms of minimizing average waiting time?",
                "option_a": "First-Come, First-Served (FCFS)",
                "option_b": "Shortest Job First (SJF) / Shortest Remaining Time First (SRTF)",
                "option_c": "Round Robin (RR)",
                "option_d": "Priority Scheduling without aging",
                "correct_option": "B",
                "marks": 1.0,
                "negative_marks": 0.25,
                "difficulty": "easy",
                "explanation": "SJF gives the minimum average waiting time for a given set of processes."
            },
            # DBMS Questions
            {
                "subject_id": sub_db.id,
                "category_id": cat_cs.id,
                "question_text": "Which normal form requires that every non-prime attribute is non-transitively dependent on every candidate key?",
                "option_a": "First Normal Form (1NF)",
                "option_b": "Second Normal Form (2NF)",
                "option_c": "Third Normal Form (3NF)",
                "option_d": "Boyce-Codd Normal Form (BCNF)",
                "correct_option": "C",
                "marks": 2.0,
                "negative_marks": 0.5,
                "difficulty": "medium",
                "explanation": "3NF removes transitive functional dependencies of non-prime attributes on candidate keys."
            },
            {
                "subject_id": sub_db.id,
                "category_id": cat_cs.id,
                "question_text": "In relational algebra, which operator corresponds to selecting specific columns from a relation?",
                "option_a": "Selection (Sigma)",
                "option_b": "Projection (Pi)",
                "option_c": "Cartesian Product (Cross)",
                "option_d": "Natural Join (Bowtie)",
                "correct_option": "B",
                "marks": 1.0,
                "negative_marks": 0.25,
                "difficulty": "easy",
                "explanation": "Projection (Pi) filters columns, whereas Selection (Sigma) filters rows."
            },
            # DSA Questions
            {
                "subject_id": sub_algo.id,
                "category_id": cat_cs.id,
                "question_text": "What is the worst-case time complexity of QuickSort when the pivot is chosen as the first element on an already sorted array?",
                "option_a": "O(N log N)",
                "option_b": "O(N)",
                "option_c": "O(N^2)",
                "option_d": "O(log N)",
                "correct_option": "C",
                "marks": 2.0,
                "negative_marks": 0.5,
                "difficulty": "easy",
                "explanation": "Unbalanced partitions on sorted input lead to recursive depth N, resulting in O(N^2) comparisons."
            },
            {
                "subject_id": sub_algo.id,
                "category_id": cat_cs.id,
                "question_text": "Which data structure is fundamentally used for Breadth-First Search (BFS) graph traversal?",
                "option_a": "Stack",
                "option_b": "Queue",
                "option_c": "Max-Heap",
                "option_d": "Binary Search Tree",
                "correct_option": "B",
                "marks": 1.0,
                "negative_marks": 0.25,
                "difficulty": "easy",
                "explanation": "BFS uses FIFO Queue, while DFS uses LIFO Stack."
            }
        ]

        created_questions = []
        for qd in questions_data:
            existing_q = db.query(Question).filter(Question.question_text == qd["question_text"]).first()
            if not existing_q:
                q = Question(**qd, is_active=True)
                db.add(q)
                db.flush()
                created_questions.append(q)
            else:
                created_questions.append(existing_q)

        # 5. Examinations
        now = datetime.now(timezone.utc)
        exam_os = db.query(Examination).filter(Examination.code == "CS301-MID-2026").first()
        if not exam_os:
            exam_os = Examination(
                title="Operating Systems Midterm 2026",
                code="CS301-MID-2026",
                description="Official mid-term examination covering Deadlocks, Memory Management, and Scheduling.",
                category_id=cat_cs.id,
                subject_id=sub_os.id,
                duration_minutes=45,
                pass_percentage=40.0,
                start_time=now - timedelta(hours=2),
                end_time=now + timedelta(days=14),
                is_active=True,
                is_published=True,
                shuffle_questions=True,
                result_release_policy="immediate"
            )
            db.add(exam_os)
            db.flush()

            # Assign OS questions
            os_qs = [q for q in created_questions if q.subject_id == sub_os.id]
            tot = 0.0
            for idx, q in enumerate(os_qs, start=1):
                db.add(ExaminationQuestion(
                    examination_id=exam_os.id,
                    question_id=q.id,
                    marks=q.marks,
                    negative_marks=q.negative_marks,
                    question_order=idx
                ))
                tot += q.marks
            exam_os.total_marks = tot

        exam_dsa = db.query(Examination).filter(Examination.code == "CS201-QUIZ-1").first()
        if not exam_dsa:
            exam_dsa = Examination(
                title="DSA & DBMS Readiness Quiz",
                code="CS201-QUIZ-1",
                description="Comprehensive screening quiz assessing foundational algorithms and database concepts.",
                category_id=cat_cs.id,
                subject_id=sub_algo.id,
                duration_minutes=30,
                pass_percentage=50.0,
                start_time=now - timedelta(hours=1),
                end_time=now + timedelta(days=21),
                is_active=True,
                is_published=True,
                shuffle_questions=False,
                result_release_policy="immediate"
            )
            db.add(exam_dsa)
            db.flush()

            # Assign DSA & DBMS questions
            dsa_qs = [q for q in created_questions if q.subject_id in (sub_algo.id, sub_db.id)]
            tot2 = 0.0
            for idx, q in enumerate(dsa_qs, start=1):
                db.add(ExaminationQuestion(
                    examination_id=exam_dsa.id,
                    question_id=q.id,
                    marks=q.marks,
                    negative_marks=q.negative_marks,
                    question_order=idx
                ))
                tot2 += q.marks
            exam_dsa.total_marks = tot2

        db.commit()
        print("✅ Demo Data Seeding Completed Successfully!")
        print("  Admin:    admin / Admin@12345")
        print("  Student1: student1 / Student@123 (Roll: CS-2026-001)")
        print("  Student2: student2 / Student@123 (Roll: CS-2026-002)")
        print("  Exams:    CS301-MID-2026, CS201-QUIZ-1")

    except Exception as exc:
        db.rollback()
        print(f"❌ Seeding error: {exc}")
    finally:
        db.close()


if __name__ == "__main__":
    seed_all()
