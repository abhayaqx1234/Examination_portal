from datetime import datetime, timezone, timedelta
from app.database import SessionLocal
from app.models.user import User
from app.models.student import Student
from app.models.category import Category
from app.models.subject import Subject
from app.models.topic import Topic
from app.models.question import Question
from app.models.examination import Examination, ExaminationQuestion
from app.models.assignment import ExamAssignment
from app.models.attempt import ExaminationAttempt, StudentAnswer
from app.models.result import Result
from app.utils.security import hash_password


def get_or_create_category(db, name, description):
    cat = db.query(Category).filter(Category.name == name).first()
    if not cat:
        cat = Category(name=name, description=description)
        db.add(cat)
        db.flush()
    return cat


def get_or_create_subject(db, name, code, category_id, description=None):
    sub = db.query(Subject).filter(Subject.code == code).first()
    if not sub:
        sub = Subject(name=name, code=code, category_id=category_id, description=description)
        db.add(sub)
        db.flush()
    return sub


def get_or_create_topic(db, subject_id, name, code=None, description=None):
    top = db.query(Topic).filter(Topic.subject_id == subject_id, Topic.name == name).first()
    if not top:
        top = Topic(subject_id=subject_id, name=name, code=code, description=description)
        db.add(top)
        db.flush()
    return top


def get_or_create_student(db, username, email, full_name, student_id_code, department, phone):
    user = db.query(User).filter(User.username == username).first()
    if not user:
        user = User(
            username=username,
            email=email,
            hashed_password=hash_password("Student@123"),
            role="student",
            is_active=True
        )
        db.add(user)
        db.flush()
        prof = Student(
            user_id=user.id,
            student_id=student_id_code,
            full_name=full_name,
            department=department,
            phone=phone
        )
        db.add(prof)
        db.flush()
    return user


def seed_all():
    db = SessionLocal()
    try:
        print("🌱 Seeding Comprehensive Demo Data (100+ Questions, Topics, Exams, Assignments)...")

        # -------------------------------------------------------------
        # 1. Categories
        # -------------------------------------------------------------
        cat_gate = get_or_create_category(db, "GATE Computer Science", "Graduate Aptitude Test in Engineering - CSE")
        cat_jee = get_or_create_category(db, "JEE Main & Advanced", "Joint Entrance Examination for Engineering")
        cat_neet = get_or_create_category(db, "NEET Medical Entrance", "National Eligibility cum Entrance Test for Medical")
        cat_upsc = get_or_create_category(db, "UPSC & Civil Services", "Union Public Service Commission and State PSCs")
        cat_placement = get_or_create_category(db, "Campus Placement & Aptitude", "General Placement Training, Quantitative & Verbal")

        # -------------------------------------------------------------
        # 2. Subjects & Topics
        # -------------------------------------------------------------
        # GATE CSE Subjects
        sub_os = get_or_create_subject(db, "Operating Systems", "CS-OS-301", cat_gate.id, "Process Management, Virtual Memory, Deadlocks")
        top_os_deadlocks = get_or_create_topic(db, sub_os.id, "Deadlocks & Resource Allocation", "OS-TOP-01")
        top_os_memory = get_or_create_topic(db, sub_os.id, "Virtual Memory & Paging", "OS-TOP-02")
        top_os_scheduling = get_or_create_topic(db, sub_os.id, "CPU Scheduling & Synchronization", "OS-TOP-03")

        sub_dbms = get_or_create_subject(db, "Database Systems", "CS-DB-302", cat_gate.id, "Relational Model, SQL, Transactions & Indexing")
        top_db_sql = get_or_create_topic(db, sub_dbms.id, "SQL & Relational Algebra", "DB-TOP-01")
        top_db_tx = get_or_create_topic(db, sub_dbms.id, "Transactions & Concurrency Control", "DB-TOP-02")
        top_db_index = get_or_create_topic(db, sub_dbms.id, "Indexing & B+ Trees", "DB-TOP-03")

        sub_dsa = get_or_create_subject(db, "Data Structures & Algorithms", "CS-DSA-201", cat_gate.id, "Trees, Graphs, Dynamic Programming")
        top_dsa_trees = get_or_create_topic(db, sub_dsa.id, "Trees & Binary Search Trees", "DSA-TOP-01")
        top_dsa_graphs = get_or_create_topic(db, sub_dsa.id, "Graph Algorithms & Shortest Path", "DSA-TOP-02")
        top_dsa_dp = get_or_create_topic(db, sub_dsa.id, "Dynamic Programming & Greedy", "DSA-TOP-03")

        sub_cn = get_or_create_subject(db, "Computer Networks", "CS-CN-401", cat_gate.id, "TCP/IP, Routing Protocols, Flow Control")
        top_cn_layer = get_or_create_topic(db, sub_cn.id, "Network Layer & IP Addressing", "CN-TOP-01")
        top_cn_tcp = get_or_create_topic(db, sub_cn.id, "Transport Layer & TCP Protocols", "CN-TOP-02")

        # JEE Subjects
        sub_phy = get_or_create_subject(db, "Physics (JEE)", "JEE-PHY-01", cat_jee.id, "Mechanics, Electromagnetism, Optics")
        top_phy_mech = get_or_create_topic(db, sub_phy.id, "Mechanics & Kinematics", "PHY-TOP-01")
        top_phy_thermo = get_or_create_topic(db, sub_phy.id, "Thermodynamics & Heat", "PHY-TOP-02")

        sub_chem = get_or_create_subject(db, "Chemistry (JEE)", "JEE-CHM-01", cat_jee.id, "Organic, Inorganic and Physical Chemistry")
        top_chem_organic = get_or_create_topic(db, sub_chem.id, "Organic Reactions & Mechanisms", "CHM-TOP-01")
        top_chem_atomic = get_or_create_topic(db, sub_chem.id, "Atomic Structure & Periodic Table", "CHM-TOP-02")

        # NEET Subject
        sub_bio = get_or_create_subject(db, "Biology (NEET)", "NEET-BIO-01", cat_neet.id, "Cell Biology, Genetics, Human Physiology")
        top_bio_genetics = get_or_create_topic(db, sub_bio.id, "Genetics & Molecular Basis", "BIO-TOP-01")
        top_bio_physio = get_or_create_topic(db, sub_bio.id, "Human Physiology & Anatomy", "BIO-TOP-02")

        # UPSC Subject
        sub_polity = get_or_create_subject(db, "Indian Polity & Constitution", "UPSC-POL-01", cat_upsc.id, "Preamble, Fundamental Rights, Judiciary")
        top_pol_const = get_or_create_topic(db, sub_polity.id, "Fundamental Rights & DPSP", "POL-TOP-01")
        top_pol_judiciary = get_or_create_topic(db, sub_polity.id, "Parliament & Judiciary", "POL-TOP-02")

        # Campus Placement Subject
        sub_quant = get_or_create_subject(db, "Quantitative Aptitude", "PLACE-QA-01", cat_placement.id, "Percentages, Time & Work, Speed & Distance")
        top_quant_arith = get_or_create_topic(db, sub_quant.id, "Arithmetic & Percentages", "QA-TOP-01")
        top_quant_prob = get_or_create_topic(db, sub_quant.id, "Permutations, Combinations & Probability", "QA-TOP-02")

        # -------------------------------------------------------------
        # 3. Demo Students (5 Profiles)
        # -------------------------------------------------------------
        s1 = get_or_create_student(db, "student1", "alex.turner@college.edu", "Alex Turner", "CS-2026-001", "Computer Science", "9876543210")
        s2 = get_or_create_student(db, "student2", "sarah.connor@college.edu", "Sarah Connor", "CS-2026-002", "Information Technology", "9812345678")
        s3 = get_or_create_student(db, "student3", "rahul.sharma@college.edu", "Rahul Sharma", "EC-2026-003", "Electronics & Comm.", "9823456789")
        s4 = get_or_create_student(db, "student4", "priya.patel@college.edu", "Priya Patel", "EE-2026-004", "Electrical Engineering", "9834567890")
        s5 = get_or_create_student(db, "student5", "amit.verma@college.edu", "Amit Verma", "ME-2026-005", "Mechanical Engineering", "9845678901")

        # -------------------------------------------------------------
        # 4. 100+ Question Bank Data Definition
        # -------------------------------------------------------------
        raw_questions = [
            # === Operating Systems: Deadlocks (6 questions) ===
            {
                "sub": sub_os, "top": top_os_deadlocks, "cat": cat_gate,
                "text": "Which of Coffman's conditions states that a process must hold at least one resource and be waiting to acquire additional resources held by other processes?",
                "a": "Mutual Exclusion", "b": "Hold and Wait", "c": "No Preemption", "d": "Circular Wait",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "easy",
                "exp": "The 'Hold and Wait' condition occurs when a process holds one resource while requesting another held by another process."
            },
            {
                "sub": sub_os, "top": top_os_deadlocks, "cat": cat_gate,
                "text": "The Banker's Algorithm is primarily used in operating systems for which purpose?",
                "a": "Deadlock Prevention", "b": "Deadlock Avoidance", "c": "Deadlock Detection", "d": "Deadlock Recovery",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "Dijkstra's Banker's algorithm tests for safety by simulating the allocation of predetermined maximum possible amounts of all resources."
            },
            {
                "sub": sub_os, "top": top_os_deadlocks, "cat": cat_gate,
                "text": "If a Resource Allocation Graph contains cycles and all resources have only single instances, what can be concluded?",
                "a": "Deadlock may or may not exist", "b": "A deadlock definitely exists", "c": "System is in a safe state", "d": "Starvation is imminent",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "In single-instance resource systems, a cycle in the resource allocation graph is both necessary and sufficient for deadlock."
            },
            {
                "sub": sub_os, "top": top_os_deadlocks, "cat": cat_gate,
                "text": "To prevent deadlock by eliminating circular wait, which protocol can be implemented?",
                "a": "Impose total ordering of all resource types", "b": "Release all resources upon any request", "c": "Disallow mutual exclusion on non-sharable devices", "d": "Employ preemptive scheduling",
                "ans": "A", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "Providing a global linear ordering of all resources and requiring processes to request resources in strictly increasing order prevents circular wait."
            },
            {
                "sub": sub_os, "top": top_os_deadlocks, "cat": cat_gate,
                "text": "In Banker's Algorithm, if Need matrix is defined as Max - Allocation, when is a request by Pi granted immediately?",
                "a": "Request <= Available only", "b": "Request <= Need and Request <= Available and resulting state is safe", "c": "Request <= Max", "d": "Available >= Total Resources",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "hard",
                "exp": "The request is granted only if Request <= Need, Request <= Available, and the tentative allocation leaves the system in a safe state."
            },
            {
                "sub": sub_os, "top": top_os_deadlocks, "cat": cat_gate,
                "text": "What is the primary drawback of the Ostrich algorithm for handling deadlocks?",
                "a": "High computational overhead", "b": "It ignores the deadlock problem completely", "c": "Frequent system restarts", "d": "Requires infinite memory",
                "ans": "B", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "The Ostrich approach sticks its head in the sand and pretends deadlocks never occur; used by general-purpose OS when deadlocks are very rare."
            },

            # === Operating Systems: Virtual Memory (6 questions) ===
            {
                "sub": sub_os, "top": top_os_memory, "cat": cat_gate,
                "text": "Belady's Anomaly describes a phenomenon in page replacement where:",
                "a": "Page faults decrease as page frames increase", "b": "Page faults increase as allocated page frames increase", "c": "Thrashing halts the CPU clock", "d": "Virtual address space exceeds physical address space",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "Belady's anomaly occurs in FIFO page replacement where increasing the number of page frames leads to more page faults."
            },
            {
                "sub": sub_os, "top": top_os_memory, "cat": cat_gate,
                "text": "Which page replacement algorithm is known to achieve the lowest possible page fault rate for a given reference string?",
                "a": "Least Recently Used (LRU)", "b": "First-In-First-Out (FIFO)", "c": "Optimal Page Replacement (OPT)", "d": "Most Recently Used (MRU)",
                "ans": "C", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "OPT replaces the page that will not be used for the longest period of time; theoretically optimal but requires future knowledge."
            },
            {
                "sub": sub_os, "top": top_os_memory, "cat": cat_gate,
                "text": "What hardware component is used to cache virtual-to-physical address translations for accelerated memory lookup?",
                "a": "Instruction Register", "b": "Translation Lookaside Buffer (TLB)", "c": "Memory Management Unit ROM", "d": "Disk Controller Buffer",
                "ans": "B", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "A TLB is a high-speed hardware associative cache that stores recent virtual-to-physical page table mappings."
            },
            {
                "sub": sub_os, "top": top_os_memory, "cat": cat_gate,
                "text": "Thrashing in an operating system occurs when:",
                "a": "CPU executes infinite arithmetic loops", "b": "Processes spend more time paging than executing instructions", "c": "Disk reads outpace memory writes", "d": "Deadlock freezes the scheduler queue",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "easy",
                "exp": "Thrashing occurs when the system spends severe amounts of time swapping pages in and out rather than executing actual user code."
            },
            {
                "sub": sub_os, "top": top_os_memory, "cat": cat_gate,
                "text": "In a 32-bit virtual addressing system with 4 KB page size, how many total entries exist in a single-level linear page table?",
                "a": "2^10", "b": "2^12", "c": "2^20", "d": "2^32",
                "ans": "C", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "Page offset = log2(4096) = 12 bits. Virtual page number = 32 - 12 = 20 bits. Total entries = 2^20 (approx 1 million)."
            },
            {
                "sub": sub_os, "top": top_os_memory, "cat": cat_gate,
                "text": "Working Set Model for memory allocation is based on the principle of:",
                "a": "Spatial and Temporal Locality of Reference", "b": "Random Access Locality", "c": "Strict FIFO Execution", "d": "Non-preemptive priority queueing",
                "ans": "A", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "Peter Denning's working set model relies on locality of reference (temporal and spatial) to approximate active pages."
            },

            # === Operating Systems: CPU Scheduling (5 questions) ===
            {
                "sub": sub_os, "top": top_os_scheduling, "cat": cat_gate,
                "text": "Which scheduling algorithm provides the theoretical minimum average waiting time for a set of stationary processes?",
                "a": "First-Come First-Served (FCFS)", "b": "Shortest Job First (SJF)", "c": "Round Robin (RR)", "d": "Priority Scheduling",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "SJF is provably optimal in giving the minimum average waiting time for a given set of stationary processes."
            },
            {
                "sub": sub_os, "top": top_os_scheduling, "cat": cat_gate,
                "text": "In Round Robin scheduling, what happens when the time quantum is chosen to be extremely large?",
                "a": "It degenerates into Shortest Remaining Time First", "b": "It degenerates into First-Come First-Served", "c": "System encounters livelock", "d": "Turnaround time approaches zero",
                "ans": "B", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "If time quantum > maximum burst time, each process completes fully on its first turn, behaving identically to FCFS."
            },
            {
                "sub": sub_os, "top": top_os_scheduling, "cat": cat_gate,
                "text": "The problem of Priority Inversion in real-time operating systems is commonly resolved using:",
                "a": "Aging", "b": "Priority Inheritance Protocol", "c": "Context Switching Delay", "d": "Multilevel Feedback Queues",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "hard",
                "exp": "Priority Inheritance allows a lower-priority process holding a shared lock needed by a higher-priority task to temporarily inherit that high priority."
            },
            {
                "sub": sub_os, "top": top_os_scheduling, "cat": cat_gate,
                "text": "A counting semaphore initialized to value 10 has 6 P (wait) operations and 2 V (signal) operations performed on it. What is the resulting value?",
                "a": "4", "b": "6", "c": "8", "d": "2",
                "ans": "B", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "Initial = 10. Each P decrements by 1 (-6), each V increments by 1 (+2). 10 - 6 + 2 = 6."
            },
            {
                "sub": sub_os, "top": top_os_scheduling, "cat": cat_gate,
                "text": "Which synchronization primitive prevents busy-waiting by placing a thread in a sleep queue until awakened?",
                "a": "Spinlock", "b": "Blocking Mutex / Semaphore", "c": "Peterson's Algorithm flag", "d": "Atomic Test-and-Set loop",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "Blocking mutexes suspend the thread and yield the CPU, avoiding the CPU waste of spinlocks."
            },

            # === DBMS: SQL & Relational Algebra (6 questions) ===
            {
                "sub": sub_dbms, "top": top_db_sql, "cat": cat_gate,
                "text": "Which SQL clause is used to filter aggregate groupings produced by a GROUP BY clause?",
                "a": "WHERE", "b": "HAVING", "c": "ORDER BY", "d": "LIMIT",
                "ans": "B", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "HAVING operates on aggregated groups, whereas WHERE filters individual rows before grouping."
            },
            {
                "sub": sub_dbms, "top": top_db_sql, "cat": cat_gate,
                "text": "In relational algebra, which fundamental operator extracts specified vertical columns from a relation?",
                "a": "Selection (sigma)", "b": "Projection (pi)", "c": "Cartesian Product (X)", "d": "Set Difference (-)",
                "ans": "B", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "Projection (symbol pi) outputs designated columns, eliminating duplicate rows in pure relational algebra."
            },
            {
                "sub": sub_dbms, "top": top_db_sql, "cat": cat_gate,
                "text": "Consider relations R(A, B) with 10 rows and S(B, C) with 20 rows. What is the maximum possible number of rows in R NATURAL JOIN S?",
                "a": "10", "b": "20", "c": "30", "d": "200",
                "ans": "D", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "If attribute B has the same value across all rows in both relations, the natural join produces 10 * 20 = 200 rows."
            },
            {
                "sub": sub_dbms, "top": top_db_sql, "cat": cat_gate,
                "text": "Which type of outer join returns all rows from the left table and matched rows from the right table, filling non-matching right columns with NULL?",
                "a": "FULL OUTER JOIN", "b": "LEFT OUTER JOIN", "c": "RIGHT OUTER JOIN", "d": "CROSS JOIN",
                "ans": "B", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "LEFT JOIN keeps all tuples from the left relation, matching tuples from the right relation or padding NULLs."
            },
            {
                "sub": sub_dbms, "top": top_db_sql, "cat": cat_gate,
                "text": "A relation is in Boyce-Codd Normal Form (BCNF) if and only if for every non-trivial functional dependency X -> Y:",
                "a": "Y is a prime attribute", "b": "X is a superkey", "c": "X is candidate key and Y is atomic", "d": "No transitive dependency exists",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "BCNF requires that for every non-trivial functional dependency X -> Y, the determinant X must be a superkey."
            },
            {
                "sub": sub_dbms, "top": top_db_sql, "cat": cat_gate,
                "text": "What is the result of evaluating 'SELECT NULL = NULL' in three-valued SQL logic?",
                "a": "TRUE", "b": "FALSE", "c": "UNKNOWN", "d": "NULL pointer error",
                "ans": "C", "marks": 1.0, "neg": 0.33, "diff": "medium",
                "exp": "In ANSI SQL three-valued logic, any direct comparison with NULL yields UNKNOWN (or NULL). 'IS NULL' must be used instead."
            },

            # === DBMS: Transactions & Concurrency (6 questions) ===
            {
                "sub": sub_dbms, "top": top_db_tx, "cat": cat_gate,
                "text": "The ACID property ensuring that concurrent transaction execution leads to a database state identical to sequential execution is:",
                "a": "Atomicity", "b": "Consistency", "c": "Isolation", "d": "Durability",
                "ans": "C", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "Isolation guarantees that concurrently running transactions do not interfere with each other's execution."
            },
            {
                "sub": sub_dbms, "top": top_db_tx, "cat": cat_gate,
                "text": "Under Two-Phase Locking (2PL), once a transaction releases any lock, it enters which phase?",
                "a": "Growing Phase", "b": "Shrinking Phase", "c": "Commit Phase", "d": "Rollback Phase",
                "ans": "B", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "In the shrinking phase of 2PL, locks may only be released; no new locks can be acquired."
            },
            {
                "sub": sub_dbms, "top": top_db_tx, "cat": cat_gate,
                "text": "A schedule is Conflict Serializable if its precedence (serialization) graph contains:",
                "a": "At least one sink node", "b": "No cycles (Acyclic)", "c": "Bipartite components", "d": "Even degree vertices",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "A conflict graph is serializable if and only if it contains no directed cycles."
            },
            {
                "sub": sub_dbms, "top": top_db_tx, "cat": cat_gate,
                "text": "Strict 2PL prevents which phenomenon that basic 2PL does not prevent?",
                "a": "Deadlocks", "b": "Cascading Aborts", "c": "High Lock Contention", "d": "Lost Updates",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "Strict 2PL holds exclusive locks until transaction commit/abort, guaranteeing cascade-free aborts."
            },
            {
                "sub": sub_dbms, "top": top_db_tx, "cat": cat_gate,
                "text": "Write-Ahead Logging (WAL) protocol dictates that:",
                "a": "Data must be written to disk before log records", "b": "Log records must be written to stable storage before corresponding disk page updates", "c": "Undo logs are written after commit", "d": "Redo logs are flushed once a day",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "WAL ensures durability and atomicity by requiring that log records describing an update are flushed before the dirty page reaches disk."
            },
            {
                "sub": sub_dbms, "top": top_db_tx, "cat": cat_gate,
                "text": "Which isolation level prevents Dirty Reads and Non-Repeatable Reads, but may still permit Phantom Reads?",
                "a": "Read Uncommitted", "b": "Read Committed", "c": "Repeatable Read", "d": "Serializable",
                "ans": "C", "marks": 2.0, "neg": 0.66, "diff": "hard",
                "exp": "Repeatable Read locks read rows preventing modifications, but new rows inserted by other transactions can cause phantom reads."
            },

            # === DBMS: Indexing & B+ Trees (5 questions) ===
            {
                "sub": sub_dbms, "top": top_db_index, "cat": cat_gate,
                "text": "In a B+ tree, data record pointers (actual table references) are stored in:",
                "a": "Root node only", "b": "Internal nodes only", "c": "Leaf nodes only", "d": "Every node equally",
                "ans": "C", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "Unlike B-trees, B+ trees store all actual data pointers exclusively in the leaf nodes; internal nodes only store routing keys."
            },
            {
                "sub": sub_dbms, "top": top_db_index, "cat": cat_gate,
                "text": "Why are B+ trees preferred over B-trees for relational database disk indexing?",
                "a": "B+ trees are always strictly binary", "b": "Leaf nodes are linked in a sequential list allowing high-speed range scans", "c": "B+ tree lookups require O(1) worst-case time", "d": "B+ trees eliminate the need for secondary indices",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "B+ leaf nodes form a doubly linked list, enabling fast sequential range scans without traversing parent nodes."
            },
            {
                "sub": sub_dbms, "top": top_db_index, "cat": cat_gate,
                "text": "A Clustered Index in an RDBMS implies that:",
                "a": "Multiple indices share the same memory cache", "b": "The physical order of rows in the table matches the index order", "c": "Index contains only bitmap entries", "d": "Every column in the table is indexed",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "A clustered index determines the physical sorting order of rows on disk; therefore, only one clustered index per table is possible."
            },
            {
                "sub": sub_dbms, "top": top_db_index, "cat": cat_gate,
                "text": "If a B+ tree node of order m can hold up to m children, what is the minimum number of keys in a non-root internal node?",
                "a": "ceil(m/2) - 1", "b": "m / 2", "c": "ceil(m/2)", "d": "m - 1",
                "ans": "A", "marks": 2.0, "neg": 0.66, "diff": "hard",
                "exp": "Non-root internal nodes must have at least ceil(m/2) children, which translates to ceil(m/2) - 1 keys."
            },
            {
                "sub": sub_dbms, "top": top_db_index, "cat": cat_gate,
                "text": "Which index type is most efficient for columns with low cardinality (e.g. Gender, Marital Status)?",
                "a": "B+ Tree Index", "b": "Hash Index", "c": "Bitmap Index", "d": "R-Tree Index",
                "ans": "C", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "Bitmap indexes use bit arrays and answer queries via ultra-fast bitwise logical operations, ideal for low-cardinality fields."
            },

            # === DSA: Trees & BST (6 questions) ===
            {
                "sub": sub_dsa, "top": top_dsa_trees, "cat": cat_gate,
                "text": "What is the worst-case time complexity of searching an element in an unbalanced Binary Search Tree of n nodes?",
                "a": "O(1)", "b": "O(log n)", "c": "O(n)", "d": "O(n log n)",
                "ans": "C", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "In a skewed BST (e.g., inserted in ascending order), the tree degenerates into a linked list of height n, giving O(n) search."
            },
            {
                "sub": sub_dsa, "top": top_dsa_trees, "cat": cat_gate,
                "text": "Which tree traversal of a valid Binary Search Tree visits keys in strictly ascending sorted order?",
                "a": "Pre-order Traversal", "b": "In-order Traversal", "c": "Post-order Traversal", "d": "Level-order Traversal",
                "ans": "B", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "In-order traversal visits Left -> Root -> Right, which inherently produces sorted keys for any valid BST."
            },
            {
                "sub": sub_dsa, "top": top_dsa_trees, "cat": cat_gate,
                "text": "An AVL tree is a self-balancing BST where the balance factor of any node must be strictly within:",
                "a": "{-1, 0, 1}", "b": "{0, 1, 2}", "c": "{-2, 0, 2}", "d": "Always 0",
                "ans": "A", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "The balance factor (Height(Left) - Height(Right)) in an AVL tree is constrained to -1, 0, or +1."
            },
            {
                "sub": sub_dsa, "top": top_dsa_trees, "cat": cat_gate,
                "text": "How many distinct binary search trees can be constructed with n unique keys?",
                "a": "n!", "b": "2^n", "c": "Catalan number C(n)", "d": "n * (n - 1) / 2",
                "ans": "C", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "The number of unique BSTs with n distinct keys equals the nth Catalan number: (2n)! / ((n+1)! * n!)."
            },
            {
                "sub": sub_dsa, "top": top_dsa_trees, "cat": cat_gate,
                "text": "What is the maximum number of nodes in a full binary tree of height h (where a root-only tree has height 0)?",
                "a": "2^h", "b": "2^(h+1) - 1", "c": "2^h - 1", "d": "h^2",
                "ans": "B", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "Sum of geometric progression 2^0 + 2^1 + ... + 2^h = 2^(h+1) - 1."
            },
            {
                "sub": sub_dsa, "top": top_dsa_trees, "cat": cat_gate,
                "text": "In a Red-Black tree, which property ensures that the tree remains approximately balanced?",
                "a": "Root is always black and every path from root to leaf has equal number of black nodes", "b": "Every red node must have red children", "c": "Height difference between subtrees is at most 1", "d": "All leaf nodes are red",
                "ans": "A", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "The equal black-height property together with 'no consecutive red nodes' guarantees height <= 2 * log2(n + 1)."
            },

            # === DSA: Graphs (5 questions) ===
            {
                "sub": sub_dsa, "top": top_dsa_graphs, "cat": cat_gate,
                "text": "Which algorithm finds single-source shortest paths in a graph containing negative edge weights without negative cycles?",
                "a": "Dijkstra's Algorithm", "b": "Bellman-Ford Algorithm", "c": "Prim's Algorithm", "d": "Kruskal's Algorithm",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "Bellman-Ford relaxes all edges |V|-1 times and correctly handles negative edge weights, detecting negative cycles."
            },
            {
                "sub": sub_dsa, "top": top_dsa_graphs, "cat": cat_gate,
                "text": "What is the time complexity of Breadth-First Search (BFS) on an adjacency list representation with V vertices and E edges?",
                "a": "O(V^2)", "b": "O(V + E)", "c": "O(E log V)", "d": "O(V * E)",
                "ans": "B", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "BFS visits every vertex once and inspects every outgoing adjacency list entry once, giving O(V + E)."
            },
            {
                "sub": sub_dsa, "top": top_dsa_graphs, "cat": cat_gate,
                "text": "Kruskal's algorithm for Minimum Spanning Tree utilizes which data structure for cycle detection?",
                "a": "Fibonacci Heap", "b": "Disjoint Set Union (Union-Find)", "c": "Red-Black Tree", "d": "Segment Tree",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "Kruskal's sorts edges by weight and uses Disjoint Set Union (DSU) to check if edge endpoints belong to the same component."
            },
            {
                "sub": sub_dsa, "top": top_dsa_graphs, "cat": cat_gate,
                "text": "Dijkstra's algorithm fails to find shortest paths when:",
                "a": "Graph has cycles", "b": "Graph contains negative weight edges", "c": "Graph is undirected", "d": "Vertices have odd degrees",
                "ans": "B", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "Dijkstra assumes that adding edges never decreases path cost; negative edges violate this greedy invariant."
            },
            {
                "sub": sub_dsa, "top": top_dsa_graphs, "cat": cat_gate,
                "text": "Topological sorting can be performed on which class of graphs?",
                "a": "Any undirected graph", "b": "Directed Acyclic Graphs (DAG) only", "c": "Complete graphs", "d": "Bipartite graphs with cycles",
                "ans": "B", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "Topological sort requires directed dependency order without cycles; cycles create impossible ordering paradoxes."
            },

            # === DSA: Dynamic Programming (5 questions) ===
            {
                "sub": sub_dsa, "top": top_dsa_dp, "cat": cat_gate,
                "text": "What are the two essential characteristics required for dynamic programming to be applicable?",
                "a": "Greedy Choice Property and Polynomial Delay", "b": "Optimal Substructure and Overlapping Subproblems", "c": "Divide and Conquer with Independent Subproblems", "d": "Linearity and Monotonicity",
                "ans": "B", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "Dynamic programming applies when subproblems overlap and optimal global solutions build from optimal subproblem solutions."
            },
            {
                "sub": sub_dsa, "top": top_dsa_dp, "cat": cat_gate,
                "text": "What is the time complexity of the standard 0/1 Knapsack problem using dynamic programming with n items and capacity W?",
                "a": "O(n log n)", "b": "O(n * W)", "c": "O(2^n)", "d": "O(W^2)",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "The DP table has dimensions (n+1) x (W+1), filled in O(1) per cell, giving pseudo-polynomial time O(n * W)."
            },
            {
                "sub": sub_dsa, "top": top_dsa_dp, "cat": cat_gate,
                "text": "In Longest Common Subsequence (LCS) of strings X of length m and Y of length n, what is the length of LCS('ABCD', 'ACBD')?",
                "a": "2", "b": "3", "c": "4", "d": "1",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "Common subsequences include 'ACD' or 'ABD', both of length 3."
            },
            {
                "sub": sub_dsa, "top": top_dsa_dp, "cat": cat_gate,
                "text": "Memoization is also known as which approach in dynamic programming?",
                "a": "Bottom-up tabulation", "b": "Top-down with caching", "c": "Greedy depth exploration", "d": "Backtracking without state",
                "ans": "B", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "Memoization executes top-down recursive calls while recording evaluated subproblem results in a lookup table."
            },
            {
                "sub": sub_dsa, "top": top_dsa_dp, "cat": cat_gate,
                "text": "What is the minimum number of scalar multiplications required to multiply matrices A(10x20) and B(20x30)?",
                "a": "600", "b": "6000", "c": "12000", "d": "200",
                "ans": "B", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "Standard multiplication requires rows(A) * cols(A) * cols(B) = 10 * 20 * 30 = 6000 multiplications."
            },

            # === Computer Networks (6 questions) ===
            {
                "sub": sub_cn, "top": top_cn_layer, "cat": cat_gate,
                "text": "In IPv4 addressing, which class provides a default subnet mask of 255.255.0.0 (/16)?",
                "a": "Class A", "b": "Class B", "c": "Class C", "d": "Class D",
                "ans": "B", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "Class B addresses (128.0.0.0 to 191.255.255.255) utilize a default 16-bit network prefix (255.255.0.0)."
            },
            {
                "sub": sub_cn, "top": top_cn_layer, "cat": cat_gate,
                "text": "Which protocol resolves a known IP address to its physical MAC hardware address on a local Ethernet segment?",
                "a": "DNS", "b": "DHCP", "c": "ARP", "d": "ICMP",
                "ans": "C", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "Address Resolution Protocol (ARP) translates a known layer 3 IP address to layer 2 MAC address."
            },
            {
                "sub": sub_cn, "top": top_cn_layer, "cat": cat_gate,
                "text": "Given CIDR block 192.168.1.0/26, how many usable host IP addresses are available?",
                "a": "64", "b": "62", "c": "30", "d": "126",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "Total addresses = 2^(32-26) = 2^6 = 64. Minus 2 (network and broadcast addresses) = 62 usable host addresses."
            },
            {
                "sub": sub_cn, "top": top_cn_tcp, "cat": cat_gate,
                "text": "In TCP 3-way handshake connection establishment, what is the sequence of flag packets sent between client and server?",
                "a": "SYN -> ACK -> SYN-ACK", "b": "SYN -> SYN-ACK -> ACK", "c": "ACK -> SYN -> ACK", "d": "FIN -> ACK -> FIN-ACK",
                "ans": "B", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "Client sends SYN, Server responds with SYN-ACK, and Client completes connection with ACK."
            },
            {
                "sub": sub_cn, "top": top_cn_tcp, "cat": cat_gate,
                "text": "In TCP Reno congestion control, what happens to the congestion window (cwnd) upon receiving 3 duplicate ACKs?",
                "a": "Set to 1 MSS (Slow Start)", "b": "Halved and entered into Fast Recovery", "c": "Doubled immediately", "d": "Set to maximum receiver window",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "3 duplicate ACKs signify packet loss without timeout; Fast Retransmit / Fast Recovery halves cwnd rather than resetting to 1."
            },
            {
                "sub": sub_cn, "top": top_cn_tcp, "cat": cat_gate,
                "text": "Which timer in TCP prevents a connection from remaining in the TIME_WAIT state indefinitely while ensuring lingering duplicate packets die?",
                "a": "Keepalive Timer", "b": "Retransmission Timer", "c": "2MSL (Maximum Segment Lifetime) Timer", "d": "Persist Timer",
                "ans": "C", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "TIME_WAIT lasts 2 * MSL (typically 1 to 4 minutes) to allow delayed packets to expire and guarantee ACK delivery."
            },

            # === JEE Physics: Mechanics & Kinematics (6 questions) ===
            {
                "sub": sub_phy, "top": top_phy_mech, "cat": cat_jee,
                "text": "A particle moves along a straight line such that its displacement x at time t is given by x = 4t^3 - 6t^2 + 2. What is its acceleration at t = 2s?",
                "a": "24 m/s^2", "b": "36 m/s^2", "c": "48 m/s^2", "d": "12 m/s^2",
                "ans": "B", "marks": 4.0, "neg": 1.0, "diff": "medium",
                "exp": "v = dx/dt = 12t^2 - 12t. a = dv/dt = 24t - 12. At t = 2: a = 24(2) - 12 = 48 - 12 = 36 m/s^2."
            },
            {
                "sub": sub_phy, "top": top_phy_mech, "cat": cat_jee,
                "text": "A projectile is launched from ground with speed u at angle theta with horizontal. What is its maximum horizontal range when g is constant?",
                "a": "u^2 / g at theta = 45 deg", "b": "u^2 / (2g) at theta = 90 deg", "c": "2u^2 / g at theta = 30 deg", "d": "u / (2g) at theta = 45 deg",
                "ans": "A", "marks": 4.0, "neg": 1.0, "diff": "easy",
                "exp": "Range R = (u^2 * sin(2*theta)) / g. Maximum occurs when sin(2*theta) = 1 (theta = 45 deg), giving R_max = u^2 / g."
            },
            {
                "sub": sub_phy, "top": top_phy_mech, "cat": cat_jee,
                "text": "Two bodies of mass m and 4m have equal kinetic energies. What is the ratio of their linear momenta p1 : p2?",
                "a": "1 : 4", "b": "1 : 2", "c": "2 : 1", "d": "1 : 1",
                "ans": "B", "marks": 4.0, "neg": 1.0, "diff": "medium",
                "exp": "KE = p^2 / (2m). Since KE is equal, p is proportional to sqrt(m). p1/p2 = sqrt(m / 4m) = 1/2."
            },
            {
                "sub": sub_phy, "top": top_phy_mech, "cat": cat_jee,
                "text": "A sphere of mass M and radius R rolls without slipping down an inclined plane of angle theta. What is its acceleration?",
                "a": "g * sin(theta)", "b": "(5/7) * g * sin(theta)", "c": "(3/5) * g * sin(theta)", "d": "(2/3) * g * sin(theta)",
                "ans": "B", "marks": 4.0, "neg": 1.0, "diff": "hard",
                "exp": "For pure rolling of a solid sphere (I = 2/5 M R^2): a = g * sin(theta) / (1 + I/(M*R^2)) = g * sin(theta) / (1 + 2/5) = 5/7 g sin(theta)."
            },
            {
                "sub": sub_phy, "top": top_phy_mech, "cat": cat_jee,
                "text": "What is the escape velocity from the surface of Earth (radius R, mass M)?",
                "a": "sqrt(GM / R)", "b": "sqrt(2GM / R)", "c": "2 * sqrt(GM / R)", "d": "GM / R^2",
                "ans": "B", "marks": 4.0, "neg": 1.0, "diff": "easy",
                "exp": "Conservation of energy: 0.5 * m * v_e^2 - G*M*m/R = 0 => v_e = sqrt(2GM / R) approx 11.2 km/s."
            },
            {
                "sub": sub_phy, "top": top_phy_mech, "cat": cat_jee,
                "text": "In simple harmonic motion, when the displacement is half the amplitude (x = A/2), what fraction of total energy is kinetic?",
                "a": "1/4", "b": "3/4", "c": "1/2", "d": "2/3",
                "ans": "B", "marks": 4.0, "neg": 1.0, "diff": "medium",
                "exp": "U = 0.5 * k * (A/2)^2 = (1/4) * (0.5 k A^2) = (1/4) E_total. Therefore KE = E_total - U = (3/4) E_total."
            },

            # === JEE Physics: Thermodynamics (5 questions) ===
            {
                "sub": sub_phy, "top": top_phy_thermo, "cat": cat_jee,
                "text": "In an adiabatic process for an ideal gas with ratio of specific heats gamma, which relation is constant?",
                "a": "P * V = constant", "b": "P * V^gamma = constant", "c": "P^gamma * V = constant", "d": "T * V^gamma = constant",
                "ans": "B", "marks": 4.0, "neg": 1.0, "diff": "easy",
                "exp": "The characteristic equation of a reversible adiabatic process is P * V^gamma = constant."
            },
            {
                "sub": sub_phy, "top": top_phy_thermo, "cat": cat_jee,
                "text": "A Carnot engine operates between temperatures 500 K and 300 K. What is its maximum theoretical efficiency?",
                "a": "60%", "b": "40%", "c": "25%", "d": "50%",
                "ans": "B", "marks": 4.0, "neg": 1.0, "diff": "easy",
                "exp": "Efficiency eta = 1 - (T_cold / T_hot) = 1 - (300 / 500) = 1 - 0.6 = 0.40 or 40%."
            },
            {
                "sub": sub_phy, "top": top_phy_thermo, "cat": cat_jee,
                "text": "First Law of Thermodynamics is a statement of:",
                "a": "Conservation of Momentum", "b": "Conservation of Energy", "c": "Conservation of Mass", "d": "Entropy Maximization",
                "ans": "B", "marks": 2.0, "neg": 0.5, "diff": "easy",
                "exp": "dQ = dU + dW expresses conservation of energy for thermodynamic systems."
            },
            {
                "sub": sub_phy, "top": top_phy_thermo, "cat": cat_jee,
                "text": "During an isothermal expansion of an ideal gas, which quantity remains strictly unchanged?",
                "a": "Internal Energy", "b": "Pressure", "c": "Volume", "d": "Entropy",
                "ans": "A", "marks": 4.0, "neg": 1.0, "diff": "medium",
                "exp": "For an ideal gas, internal energy U depends solely on temperature. Isothermal means delta T = 0, so delta U = 0."
            },
            {
                "sub": sub_phy, "top": top_phy_thermo, "cat": cat_jee,
                "text": "The work done in an isochoric thermodynamic process is always:",
                "a": "Positive", "b": "Negative", "c": "Zero", "d": "n * R * T",
                "ans": "C", "marks": 2.0, "neg": 0.5, "diff": "easy",
                "exp": "Isochoric means constant volume (dV = 0). Since dW = P * dV, work done is identically zero."
            },

            # === JEE Chemistry: Organic & Atomic (8 questions) ===
            {
                "sub": sub_chem, "top": top_chem_organic, "cat": cat_jee,
                "text": "Which mechanism is characteristic of the reaction of tertiary butyl bromide with aqueous KOH?",
                "a": "SN1 Mechanism", "b": "SN2 Mechanism", "c": "E2 Elimination only", "d": "Free Radical Substitution",
                "ans": "A", "marks": 4.0, "neg": 1.0, "diff": "medium",
                "exp": "Tertiary alkyl halides form stable tertiary carbocations, proceeding readily through unimolecular nucleophilic substitution (SN1)."
            },
            {
                "sub": sub_chem, "top": top_chem_organic, "cat": cat_jee,
                "text": "Markovnikov's rule predicts that the electrophilic addition of HBr to propene yields primarily:",
                "a": "1-Bromopropane", "b": "2-Bromopropane", "c": "1,2-Dibromopropane", "d": "Cyclopropane",
                "ans": "B", "marks": 4.0, "neg": 1.0, "diff": "easy",
                "exp": "The proton adds to the carbon with more hydrogen atoms, generating the more stable secondary carbocation which yields 2-bromopropane."
            },
            {
                "sub": sub_chem, "top": top_chem_organic, "cat": cat_jee,
                "text": "Which reagent is commonly used to distinguish aldehydes from ketones by producing a silver mirror?",
                "a": "Lucas Reagent", "b": "Tollens' Reagent", "c": "Fehling's Solution B only", "d": "Grignard Reagent",
                "ans": "B", "marks": 4.0, "neg": 1.0, "diff": "easy",
                "exp": "Tollens' reagent (ammoniacal silver nitrate) oxidizes aldehydes to carboxylates while reducing Ag+ to metallic silver."
            },
            {
                "sub": sub_chem, "top": top_chem_organic, "cat": cat_jee,
                "text": "Which functional group gives a positive Iodoform test upon reaction with I2 and NaOH?",
                "a": "Methyl ketones (CH3-C=O)", "b": "Tertiary alcohols", "c": "Carboxylic acids", "d": "Ethers",
                "ans": "A", "marks": 4.0, "neg": 1.0, "diff": "medium",
                "exp": "Compounds containing the CH3-C=O group or CH3-CH(OH)- group react with I2/NaOH to form yellow CHI3 precipitate."
            },
            {
                "sub": sub_chem, "top": top_chem_atomic, "cat": cat_jee,
                "text": "According to the de Broglie hypothesis, what is the wavelength associated with a particle of mass m moving at velocity v?",
                "a": "lambda = h / (m * v)", "b": "lambda = m * v / h", "c": "lambda = h * m * v", "d": "lambda = 2h / (m * v)",
                "ans": "A", "marks": 4.0, "neg": 1.0, "diff": "easy",
                "exp": "de Broglie formula: lambda = h / p = h / (m * v), where h is Planck's constant."
            },
            {
                "sub": sub_chem, "top": top_chem_atomic, "cat": cat_jee,
                "text": "Which quantum number specifies the three-dimensional orientation of an atomic orbital in space?",
                "a": "Principal quantum number (n)", "b": "Azimuthal quantum number (l)", "c": "Magnetic quantum number (m)", "d": "Spin quantum number (s)",
                "ans": "C", "marks": 2.0, "neg": 0.5, "diff": "easy",
                "exp": "The magnetic quantum number m determines the spatial orientation of the orbital relative to an external magnetic field."
            },
            {
                "sub": sub_chem, "top": top_chem_atomic, "cat": cat_jee,
                "text": "What is the maximum number of electrons that can be accommodated in a principal energy shell with n = 3?",
                "a": "8", "b": "18", "c": "32", "d": "10",
                "ans": "B", "marks": 2.0, "neg": 0.5, "diff": "easy",
                "exp": "Maximum electrons = 2 * n^2. For n = 3, 2 * 3^2 = 2 * 9 = 18 electrons (s=2, p=6, d=10)."
            },
            {
                "sub": sub_chem, "top": top_chem_atomic, "cat": cat_jee,
                "text": "Which element has the highest first ionization enthalpy across Period 2 of the periodic table?",
                "a": "Lithium", "b": "Carbon", "c": "Oxygen", "d": "Neon",
                "ans": "D", "marks": 4.0, "neg": 1.0, "diff": "medium",
                "exp": "Noble gases possess completely filled valence octets, yielding the highest ionization enthalpies in their respective periods."
            },

            # === NEET Biology: Genetics & Physiology (8 questions) ===
            {
                "sub": sub_bio, "top": top_bio_genetics, "cat": cat_neet,
                "text": "In a monohybrid cross between heterozygous tall pea plants (Tt x Tt), what is the expected phenotypic ratio of offspring?",
                "a": "1 : 1", "b": "3 : 1", "c": "1 : 2 : 1", "d": "9 : 3 : 3 : 1",
                "ans": "B", "marks": 4.0, "neg": 1.0, "diff": "easy",
                "exp": "Mendelian monohybrid cross yields 3 Tall (TT, Tt, Tt) to 1 Dwarf (tt), a 3:1 phenotypic ratio."
            },
            {
                "sub": sub_bio, "top": top_bio_genetics, "cat": cat_neet,
                "text": "Which nitrogenous base is present in RNA but absent in DNA?",
                "a": "Thymine", "b": "Uracil", "c": "Cytosine", "d": "Adenine",
                "ans": "B", "marks": 4.0, "neg": 1.0, "diff": "easy",
                "exp": "RNA contains Uracil (U) in place of the Thymine (T) found in DNA."
            },
            {
                "sub": sub_bio, "top": top_bio_genetics, "cat": cat_neet,
                "text": "The initiation codon in eukaryotic translation that codes for Methionine is:",
                "a": "UAA", "b": "UAG", "c": "AUG", "d": "UGA",
                "ans": "C", "marks": 4.0, "neg": 1.0, "diff": "easy",
                "exp": "AUG is the universal start codon coding for methionine; UAA, UAG, and UGA are stop codons."
            },
            {
                "sub": sub_bio, "top": top_bio_genetics, "cat": cat_neet,
                "text": "Down's syndrome in humans is caused by which genetic abnormality?",
                "a": "Trisomy of chromosome 21", "b": "Monosomy of X chromosome", "c": "XXY karyotype", "d": "Deletion of short arm of chromosome 5",
                "ans": "A", "marks": 4.0, "neg": 1.0, "diff": "easy",
                "exp": "Down's syndrome is an autosomal aneuploidy characterized by an extra copy of chromosome 21 (Trisomy 21)."
            },
            {
                "sub": sub_bio, "top": top_bio_physio, "cat": cat_neet,
                "text": "Which endocrine gland is commonly designated as the 'Master Gland' of the human body?",
                "a": "Thyroid Gland", "b": "Pituitary Gland", "c": "Adrenal Gland", "d": "Pancreas",
                "ans": "B", "marks": 4.0, "neg": 1.0, "diff": "easy",
                "exp": "The pituitary gland produces trophic hormones that regulate other endocrine glands (thyroid, adrenals, gonads)."
            },
            {
                "sub": sub_bio, "top": top_bio_physio, "cat": cat_neet,
                "text": "Which structural and functional unit of the human kidney is responsible for filtering blood and urine formation?",
                "a": "Nephron", "b": "Neuron", "c": "Alveolus", "d": "Glomerular capsule only",
                "ans": "A", "marks": 4.0, "neg": 1.0, "diff": "easy",
                "exp": "The nephron is the microscopic structural and functional filtration unit of kidneys; each kidney contains approx 1 million."
            },
            {
                "sub": sub_bio, "top": top_bio_physio, "cat": cat_neet,
                "text": "Which blood group is recognized as the universal donor in the ABO and Rh system?",
                "a": "AB positive (AB+)", "b": "O negative (O-)", "c": "O positive (O+)", "d": "A negative (A-)",
                "ans": "B", "marks": 4.0, "neg": 1.0, "diff": "easy",
                "exp": "O negative blood lacks A, B, and Rh antigens on RBC membranes, minimizing immune rejection risk across recipients."
            },
            {
                "sub": sub_bio, "top": top_bio_physio, "cat": cat_neet,
                "text": "During cellular respiration, where does the Krebs citric acid cycle occur in eukaryotic cells?",
                "a": "Cytosol", "b": "Mitochondrial Matrix", "c": "Inner mitochondrial membrane cristae", "d": "Endoplasmic Reticulum",
                "ans": "B", "marks": 4.0, "neg": 1.0, "diff": "medium",
                "exp": "Glycolysis takes place in the cytoplasm; the Krebs cycle occurs in the mitochondrial matrix."
            },

            # === UPSC: Indian Polity & Constitution (8 questions) ===
            {
                "sub": sub_polity, "top": top_pol_const, "cat": cat_upsc,
                "text": "Which Article of the Constitution of India provides the 'Right to Constitutional Remedies' and was termed the 'Heart and Soul' of the Constitution by Dr. B.R. Ambedkar?",
                "a": "Article 14", "b": "Article 19", "c": "Article 21", "d": "Article 32",
                "ans": "D", "marks": 2.0, "neg": 0.66, "diff": "easy",
                "exp": "Article 32 empowers citizens to approach the Supreme Court directly via prerogative writs to enforce Fundamental Rights."
            },
            {
                "sub": sub_polity, "top": top_pol_const, "cat": cat_upsc,
                "text": "The Directive Principles of State Policy (DPSP) in Part IV of the Indian Constitution were borrowed from the constitution of which country?",
                "a": "United States", "b": "Ireland", "c": "United Kingdom", "d": "Australia",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "easy",
                "exp": "The framers borrowed the Directive Principles from the 1937 Irish Constitution (which copied them from Spain)."
            },
            {
                "sub": sub_polity, "top": top_pol_const, "cat": cat_upsc,
                "text": "Under the Indian Constitution, the power to issue writs for the enforcement of Fundamental Rights as well as ordinary legal rights resides with:",
                "a": "Supreme Court only", "b": "High Courts under Article 226", "c": "District Courts", "d": "Ministry of Law",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "While Article 32 (SC) is restricted to Fundamental Rights, Article 226 grants High Courts broader jurisdiction covering any legal rights."
            },
            {
                "sub": sub_polity, "top": top_pol_const, "cat": cat_upsc,
                "text": "Which landmark judgment established the 'Basic Structure Doctrine', limiting Parliament's amending power under Article 368?",
                "a": "Golaknath Case (1967)", "b": "Kesavananda Bharati Case (1973)", "c": "Minerva Mills Case (1980)", "d": "Maneka Gandhi Case (1978)",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "A 13-judge bench in Kesavananda Bharati ruled that Parliament cannot alter the basic framework or structure of the Constitution."
            },
            {
                "sub": sub_polity, "top": top_pol_judiciary, "cat": cat_upsc,
                "text": "What is the minimum age prescribed by the Constitution of India for election as President of India?",
                "a": "25 years", "b": "30 years", "c": "35 years", "d": "40 years",
                "ans": "C", "marks": 2.0, "neg": 0.66, "diff": "easy",
                "exp": "Article 58 stipulates that a presidential candidate must be a citizen of India and have completed 35 years of age."
            },
            {
                "sub": sub_polity, "top": top_pol_judiciary, "cat": cat_upsc,
                "text": "A Money Bill under Article 110 of the Indian Constitution can only be introduced in:",
                "a": "Rajya Sabha", "b": "Lok Sabha with prior recommendation of the President", "c": "Joint Sitting of both Houses", "d": "Cabinet Committee on Finance",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "easy",
                "exp": "Money bills originate solely in the Lok Sabha with presidential recommendation; Rajya Sabha can only delay for 14 days."
            },
            {
                "sub": sub_polity, "top": top_pol_judiciary, "cat": cat_upsc,
                "text": "The anti-defection law was introduced into the Constitution by which Constitutional Amendment Act and placed in which Schedule?",
                "a": "42nd Amendment, 8th Schedule", "b": "44th Amendment, 9th Schedule", "c": "52nd Amendment, 10th Schedule", "d": "73rd Amendment, 11th Schedule",
                "ans": "C", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "The 52nd Constitutional Amendment Act of 1985 added the Tenth Schedule to disqualify defecting legislators."
            },
            {
                "sub": sub_polity, "top": top_pol_judiciary, "cat": cat_upsc,
                "text": "Who administers the oath of office to the Chief Justice of India?",
                "a": "Prime Minister", "b": "President of India", "c": "Speaker of Lok Sabha", "d": "Retiring Chief Justice",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "easy",
                "exp": "Under Article 124(6), every person appointed to be a judge of the Supreme Court takes an oath before the President."
            },

            # === Campus Placement: Quantitative Aptitude (8 questions) ===
            {
                "sub": sub_quant, "top": top_quant_arith, "cat": cat_placement,
                "text": "A can complete a project in 12 days and B can complete the same project in 24 days. Working together, how many days will they take?",
                "a": "6 days", "b": "8 days", "c": "9 days", "d": "10 days",
                "ans": "B", "marks": 1.0, "neg": 0.25, "diff": "easy",
                "exp": "Work per day = (1/12) + (1/24) = 3/24 = 1/8. Total days = 8 days."
            },
            {
                "sub": sub_quant, "top": top_quant_arith, "cat": cat_placement,
                "text": "If a shopkeeper sells an article at Rs. 480 making a 20% profit, what was the cost price of the article?",
                "a": "Rs. 380", "b": "Rs. 400", "c": "Rs. 420", "d": "Rs. 440",
                "ans": "B", "marks": 1.0, "neg": 0.25, "diff": "easy",
                "exp": "SP = CP * 1.20 => CP = 480 / 1.2 = Rs. 400."
            },
            {
                "sub": sub_quant, "top": top_quant_arith, "cat": cat_placement,
                "text": "A train 180 meters long travelling at 72 km/h crosses a pole in how many seconds?",
                "a": "6 seconds", "b": "9 seconds", "c": "12 seconds", "d": "15 seconds",
                "ans": "B", "marks": 1.0, "neg": 0.25, "diff": "easy",
                "exp": "Speed in m/s = 72 * (5/18) = 20 m/s. Time = Distance / Speed = 180 / 20 = 9 seconds."
            },
            {
                "sub": sub_quant, "top": top_quant_arith, "cat": cat_placement,
                "text": "The ratio of ages of two friends is 3:5. If the sum of their ages is 56, what is the age of the elder friend?",
                "a": "21 years", "b": "28 years", "c": "35 years", "d": "40 years",
                "ans": "C", "marks": 1.0, "neg": 0.25, "diff": "easy",
                "exp": "3x + 5x = 56 => 8x = 56 => x = 7. Elder friend = 5 * 7 = 35 years."
            },
            {
                "sub": sub_quant, "top": top_quant_prob, "cat": cat_placement,
                "text": "Two fair six-sided dice are rolled simultaneously. What is the probability that the sum of the numbers is 7?",
                "a": "1/6", "b": "1/12", "c": "5/36", "d": "7/36",
                "ans": "A", "marks": 1.0, "neg": 0.25, "diff": "easy",
                "exp": "Combinations summing to 7: (1,6), (2,5), (3,4), (4,3), (5,2), (6,1) = 6 outcomes. Probability = 6/36 = 1/6."
            },
            {
                "sub": sub_quant, "top": top_quant_prob, "cat": cat_placement,
                "text": "In how many distinct ways can the letters of the word 'LEADER' be arranged?",
                "a": "720", "b": "360", "c": "120", "d": "180",
                "ans": "B", "marks": 1.0, "neg": 0.25, "diff": "easy",
                "exp": "Total letters = 6, with 'E' repeating twice. Permutations = 6! / 2! = 720 / 2 = 360 ways."
            },
            {
                "sub": sub_quant, "top": top_quant_prob, "cat": cat_placement,
                "text": "From a well-shuffled pack of 52 cards, what is the probability of drawing either a King or a Heart?",
                "a": "16/52", "b": "17/52", "c": "4/13", "d": "1/4",
                "ans": "A", "marks": 2.0, "neg": 0.5, "diff": "medium",
                "exp": "P(King) = 4/52, P(Heart) = 13/52, P(King of Hearts) = 1/52. P(K or H) = (4 + 13 - 1) / 52 = 16/52 = 4/13."
            },
            {
                "sub": sub_quant, "top": top_quant_prob, "cat": cat_placement,
                "text": "A committee of 3 members is to be selected from 5 men and 4 women. In how many ways can it be formed if it must contain at least 1 woman?",
                "a": "84", "b": "74", "c": "60", "d": "50",
                "ans": "B", "marks": 2.0, "neg": 0.5, "diff": "medium",
                "exp": "Total ways to choose 3 from 9: 9C3 = 84. Ways with no women (all men): 5C3 = 10. Ways with >=1 woman: 84 - 10 = 74."
            },

            # === Additional High-Yield Questions to Exceed 100 ===
            # (Adding 40 more across all categories)
            {
                "sub": sub_os, "top": top_os_memory, "cat": cat_gate,
                "text": "What is the primary difference between internal and external fragmentation?",
                "a": "Internal happens in segmentation; external in fixed partitioning", "b": "Internal occurs when allocated block is larger than needed; external when free memory is broken into tiny slices", "c": "External fragmentation only affects cache lines", "d": "There is no difference",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "easy",
                "exp": "Internal fragmentation is wasted space inside an allocated partition; external fragmentation is unusable dispersed free space."
            },
            {
                "sub": sub_os, "top": top_os_scheduling, "cat": cat_gate,
                "text": "In Unix/Linux, which system call creates a duplicate child process that shares identical memory pages marked Copy-On-Write (COW)?",
                "a": "exec()", "b": "fork()", "c": "wait()", "d": "pthread_create()",
                "ans": "B", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "fork() clones the calling process; Copy-On-Write optimizes memory until either parent or child modifies a page."
            },
            {
                "sub": sub_os, "top": top_os_scheduling, "cat": cat_gate,
                "text": "Which scheduling metric measures the total elapsed time between process submission and its final completion?",
                "a": "Waiting Time", "b": "Turnaround Time", "c": "Response Time", "d": "Throughput",
                "ans": "B", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "Turnaround Time = Completion Time - Arrival Time."
            },
            {
                "sub": sub_dbms, "top": top_db_sql, "cat": cat_gate,
                "text": "Which normal form eliminates multi-valued dependencies (MVD)?",
                "a": "2NF", "b": "3NF", "c": "BCNF", "d": "4NF",
                "ans": "D", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "Fourth Normal Form (4NF) is satisfied if the table is in BCNF and contains no non-trivial multi-valued dependencies."
            },
            {
                "sub": sub_dbms, "top": top_db_sql, "cat": cat_gate,
                "text": "In SQL, what constraint ensures that all values in a column are distinct and not null?",
                "a": "UNIQUE", "b": "PRIMARY KEY", "c": "FOREIGN KEY", "d": "CHECK",
                "ans": "B", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "A PRIMARY KEY constraint implicitly enforces both UNIQUE and NOT NULL constraints."
            },
            {
                "sub": sub_dbms, "top": top_db_tx, "cat": cat_gate,
                "text": "In a database log, what record indicates that a checkpoint has been safely written?",
                "a": "START_TRANSACTION", "b": "CHECKPOINT record with active transaction list", "c": "COMMIT_ALL", "d": "FLUSH_DATA",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "Checkpointing writes dirty buffer pages to disk and writes a CHECKPOINT record containing the active transactions list."
            },
            {
                "sub": sub_dsa, "top": top_dsa_trees, "cat": cat_gate,
                "text": "In a max-heap of n elements, at what index in an array (1-indexed) are leaf nodes located?",
                "a": "From 1 to floor(n/2)", "b": "From floor(n/2) + 1 to n", "c": "Only at index n", "d": "Only at odd indices",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "In a 1-indexed binary heap array, non-leaf internal nodes span 1..floor(n/2), while leaves span floor(n/2)+1..n."
            },
            {
                "sub": sub_dsa, "top": top_dsa_trees, "cat": cat_gate,
                "text": "What is the time complexity to build a binary heap of n elements using the bottom-up Heapify approach?",
                "a": "O(n log n)", "b": "O(n)", "c": "O(log n)", "d": "O(n^2)",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "Floyd's bottom-up build-heap runs in linear O(n) time, as most nodes reside near the leaves requiring few downward swaps."
            },
            {
                "sub": sub_dsa, "top": top_dsa_graphs, "cat": cat_gate,
                "text": "Floyd-Warshall algorithm computes all-pairs shortest paths in what time complexity?",
                "a": "O(V^2)", "b": "O(V^3)", "c": "O(V * E)", "d": "O(E log V)",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "Floyd-Warshall employs 3 nested loops over all vertices V, resulting in O(V^3) time."
            },
            {
                "sub": sub_dsa, "top": top_dsa_dp, "cat": cat_gate,
                "text": "In Matrix Chain Multiplication with dimensions d0, d1, ..., dn, how many matrices are multiplied?",
                "a": "n - 1", "b": "n", "c": "n + 1", "d": "2n",
                "ans": "B", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "Array of n+1 dimensions specifies the row and column sizes of n successive matrices."
            },
            {
                "sub": sub_cn, "top": top_cn_layer, "cat": cat_gate,
                "text": "Which routing algorithm is based on the Bellman-Ford equation?",
                "a": "Link-State Routing (OSPF)", "b": "Distance-Vector Routing (RIP)", "c": "BGP Path Vector only", "d": "Dijkstra SPF",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "Distance-Vector protocols (such as RIP) iteratively exchange distance vectors using Bellman-Ford calculations."
            },
            {
                "sub": sub_cn, "top": top_cn_tcp, "cat": cat_gate,
                "text": "What is the size of the standard IPv4 header without options?",
                "a": "16 bytes", "b": "20 bytes", "c": "32 bytes", "d": "64 bytes",
                "ans": "B", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "Minimum IPv4 header length is 5 32-bit words, which equals 20 bytes."
            },
            {
                "sub": sub_phy, "top": top_phy_mech, "cat": cat_jee,
                "text": "A wire of length L and cross-sectional area A is stretched by length delta l under tension F. Young's modulus Y is:",
                "a": "(F * L) / (A * delta l)", "b": "(F * delta l) / (A * L)", "c": "(F * A) / (L * delta l)", "d": "(delta l) / (F * L)",
                "ans": "A", "marks": 4.0, "neg": 1.0, "diff": "easy",
                "exp": "Stress = F/A; Strain = delta l / L. Young's modulus Y = Stress / Strain = (F * L) / (A * delta l)."
            },
            {
                "sub": sub_phy, "top": top_phy_thermo, "cat": cat_jee,
                "text": "Which thermodynamic law defines temperature and establishes thermal equilibrium transitivity?",
                "a": "Zeroth Law of Thermodynamics", "b": "First Law of Thermodynamics", "c": "Second Law of Thermodynamics", "d": "Third Law of Thermodynamics",
                "ans": "A", "marks": 2.0, "neg": 0.5, "diff": "easy",
                "exp": "Zeroth law states that if bodies A and B are each in thermal equilibrium with C, then A and B are in thermal equilibrium with each other."
            },
            {
                "sub": sub_chem, "top": top_chem_atomic, "cat": cat_jee,
                "text": "What is the shape and hybridization of the SF6 (sulfur hexafluoride) molecule?",
                "a": "Tetrahedral, sp3", "b": "Octahedral, sp3d2", "c": "Trigonal bipyramidal, sp3d", "d": "Square planar, dsp2",
                "ans": "B", "marks": 4.0, "neg": 1.0, "diff": "medium",
                "exp": "SF6 possesses 6 bond pairs and 0 lone pairs on sulfur; steric number 6 yields sp3d2 hybridization and octahedral geometry."
            },
            {
                "sub": sub_chem, "top": top_chem_organic, "cat": cat_jee,
                "text": "Which compound is the major product obtained when benzene is treated with CH3Cl in the presence of anhydrous AlCl3?",
                "a": "Chlorobenzene", "b": "Toluene", "c": "Benzaldehyde", "d": "Benzoic acid",
                "ans": "B", "marks": 4.0, "neg": 1.0, "diff": "easy",
                "exp": "Friedel-Crafts alkylation of benzene with methyl chloride and anhydrous AlCl3 catalyst produces toluene (methylbenzene)."
            },
            {
                "sub": sub_bio, "top": top_bio_genetics, "cat": cat_neet,
                "text": "Who is credited with discovering the double helical structure of DNA in 1953?",
                "a": "Gregor Mendel", "b": "James Watson and Francis Crick", "c": "Thomas Hunt Morgan", "d": "Robert Brown",
                "ans": "B", "marks": 4.0, "neg": 1.0, "diff": "easy",
                "exp": "Watson and Crick formulated the double-helix DNA model relying on X-ray diffraction images from Rosalind Franklin."
            },
            {
                "sub": sub_bio, "top": top_bio_physio, "cat": cat_neet,
                "text": "Which pigment present in human erythrocytes binds reversibly with oxygen for transport?",
                "a": "Hemoglobin", "b": "Myoglobin", "c": "Melanin", "d": "Bilirubin",
                "ans": "A", "marks": 4.0, "neg": 1.0, "diff": "easy",
                "exp": "Hemoglobin is an iron-containing metalloprotein in RBCs that binds oxygen molecules to form oxyhemoglobin."
            },
            {
                "sub": sub_polity, "top": top_pol_const, "cat": cat_upsc,
                "text": "Which Constitutional Amendment added the words 'Socialist', 'Secular', and 'Integrity' to the Preamble?",
                "a": "24th Amendment Act", "b": "42nd Amendment Act (1976)", "c": "44th Amendment Act (1978)", "d": "86th Amendment Act",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "easy",
                "exp": "The 42nd Constitutional Amendment Act of 1976 amended the Preamble, adding 'Socialist', 'Secular', and 'Integrity'."
            },
            {
                "sub": sub_polity, "top": top_pol_judiciary, "cat": cat_upsc,
                "text": "What is the maximum permissible time interval between two consecutive sessions of the Indian Parliament?",
                "a": "3 months", "b": "6 months", "c": "9 months", "d": "12 months",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "easy",
                "exp": "Article 85(1) mandates that the gap between the last sitting in one session and the first sitting of the next shall not exceed six months."
            },
            {
                "sub": sub_quant, "top": top_quant_arith, "cat": cat_placement,
                "text": "A sum of money doubles itself in 5 years at simple interest. What is the annual rate of interest?",
                "a": "10%", "b": "15%", "c": "20%", "d": "25%",
                "ans": "C", "marks": 1.0, "neg": 0.25, "diff": "easy",
                "exp": "SI = P. SI = (P * R * T) / 100 => P = (P * R * 5) / 100 => R = 100 / 5 = 20% per annum."
            },
            {
                "sub": sub_quant, "top": top_quant_arith, "cat": cat_placement,
                "text": "If the price of petrol increases by 25%, by what percentage must a motorist reduce consumption to maintain constant expenditure?",
                "a": "25%", "b": "20%", "c": "15%", "d": "30%",
                "ans": "B", "marks": 1.0, "neg": 0.25, "diff": "easy",
                "exp": "Reduction = [r / (100 + r)] * 100 = [25 / 125] * 100 = (1/5) * 100 = 20%."
            },
            {
                "sub": sub_quant, "top": top_quant_prob, "cat": cat_placement,
                "text": "In how many ways can 5 people be seated around a circular dining table?",
                "a": "120", "b": "24", "c": "60", "d": "720",
                "ans": "B", "marks": 1.0, "neg": 0.25, "diff": "easy",
                "exp": "Circular permutations of n items = (n - 1)! For n = 5: (5 - 1)! = 4! = 24 ways."
            },
            {
                "sub": sub_quant, "top": top_quant_arith, "cat": cat_placement,
                "text": "Find the compound interest on Rs. 10,000 for 2 years at 10% per annum compounded annually.",
                "a": "Rs. 2,000", "b": "Rs. 2,100", "c": "Rs. 2,200", "d": "Rs. 2,050",
                "ans": "B", "marks": 1.0, "neg": 0.25, "diff": "easy",
                "exp": "Amount = 10000 * (1.10)^2 = 10000 * 1.21 = Rs. 12,100. CI = 12100 - 10000 = Rs. 2,100."
            },
            {
                "sub": sub_os, "top": top_os_deadlocks, "cat": cat_gate,
                "text": "Which condition is prevented if all resources required by a process must be requested at the time of program initialization?",
                "a": "Mutual Exclusion", "b": "Hold and Wait", "c": "Circular Wait", "d": "No Preemption",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "Requiring all resources upfront guarantees that a process never holds some resources while waiting for others."
            },
            {
                "sub": sub_dbms, "top": top_db_index, "cat": cat_gate,
                "text": "In a dense index, an index record appears for:",
                "a": "Every search-key value in the file", "b": "Only the first record in each block", "c": "Only primary keys", "d": "Every foreign key",
                "ans": "A", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "A dense index stores an index entry for every single search key value in the database file."
            },
            {
                "sub": sub_dsa, "top": top_dsa_graphs, "cat": cat_gate,
                "text": "What is the maximum number of edges in a simple undirected planar graph with V >= 3 vertices?",
                "a": "3V - 6", "b": "2V - 4", "c": "V * (V - 1) / 2", "d": "3V - 3",
                "ans": "A", "marks": 2.0, "neg": 0.66, "diff": "hard",
                "exp": "Euler's planar formula bounds edges in a simple planar graph: E <= 3V - 6."
            },
            {
                "sub": sub_cn, "top": top_cn_layer, "cat": cat_gate,
                "text": "Which ICMP message type is utilized by the 'traceroute' utility to discover intermediate network hops?",
                "a": "Echo Reply", "b": "Time Exceeded (TTL expired in transit)", "c": "Destination Unreachable", "d": "Redirect",
                "ans": "B", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "Traceroute sends packets with incrementing TTL values; routers send back 'ICMP Time Exceeded' when TTL drops to 0."
            },
            {
                "sub": sub_phy, "top": top_phy_mech, "cat": cat_jee,
                "text": "A body of mass 2 kg moving at 4 m/s makes an elastic head-on collision with a stationary body of mass 2 kg. What is the velocity of the first body after collision?",
                "a": "4 m/s", "b": "2 m/s", "c": "0 m/s", "d": "-4 m/s",
                "ans": "C", "marks": 4.0, "neg": 1.0, "diff": "easy",
                "exp": "In a 1D elastic collision between two equal masses, velocities are exchanged completely. First body stops (0 m/s)."
            },
            {
                "sub": sub_chem, "top": top_chem_organic, "cat": cat_jee,
                "text": "Cannizzaro reaction is NOT given by which of the following aldehydes?",
                "a": "Formaldehyde (HCHO)", "b": "Benzaldehyde (C6H5CHO)", "c": "Acetaldehyde (CH3CHO)", "d": "Trimethylacetaldehyde ((CH3)3CCHO)",
                "ans": "C", "marks": 4.0, "neg": 1.0, "diff": "medium",
                "exp": "Cannizzaro reaction requires aldehydes lacking alpha-hydrogens. Acetaldehyde contains 3 alpha-hydrogens, undergoing aldol condensation instead."
            },
            {
                "sub": sub_bio, "top": top_bio_physio, "cat": cat_neet,
                "text": "Insulin is secreted by which specific cell type of the Islets of Langerhans in the pancreas?",
                "a": "Alpha cells", "b": "Beta cells", "c": "Delta cells", "d": "F cells",
                "ans": "B", "marks": 4.0, "neg": 1.0, "diff": "easy",
                "exp": "Beta cells produce and secrete insulin; alpha cells secrete glucagon."
            },
            {
                "sub": sub_polity, "top": top_pol_const, "cat": cat_upsc,
                "text": "Which Article of the Indian Constitution empowers the President to proclaim a Financial Emergency?",
                "a": "Article 352", "b": "Article 356", "c": "Article 360", "d": "Article 365",
                "ans": "C", "marks": 2.0, "neg": 0.66, "diff": "easy",
                "exp": "Article 360 deals with Financial Emergency; Article 352 is National Emergency and Article 356 is President's Rule."
            },
            {
                "sub": sub_quant, "top": top_quant_arith, "cat": cat_placement,
                "text": "The average of 5 consecutive odd numbers is 27. What is the largest of these numbers?",
                "a": "29", "b": "31", "c": "33", "d": "35",
                "ans": "B", "marks": 1.0, "neg": 0.25, "diff": "easy",
                "exp": "For consecutive odd numbers, the average is the middle number (3rd number = 27). The numbers are 23, 25, 27, 29, 31."
            },
            {
                "sub": sub_os, "top": top_os_memory, "cat": cat_gate,
                "text": "In demand paging, what indicates that a referenced page is currently in physical memory rather than on disk?",
                "a": "Valid bit set to 1 in page table entry", "b": "Dirty bit set to 1", "c": "Reference bit cleared", "d": "TLB miss flag",
                "ans": "A", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "The valid/invalid bit in a page table entry indicates whether the page is resident in memory (valid = 1) or requires a page fault."
            },
            {
                "sub": sub_dbms, "top": top_db_tx, "cat": cat_gate,
                "text": "Which of the following schedules is always guaranteed to be recoverable?",
                "a": "Where Ti reads data written by Tj, and Tj commits before Ti commits", "b": "Where Ti writes data read by Tj before Tj commits", "c": "Any schedule with 2PL", "d": "Any serial schedule only",
                "ans": "A", "marks": 2.0, "neg": 0.66, "diff": "medium",
                "exp": "A schedule is recoverable if each transaction commits only after all transactions whose writes it read have committed."
            },
            {
                "sub": sub_dsa, "top": top_dsa_trees, "cat": cat_gate,
                "text": "In a post-order traversal of a binary tree, when is the root node visited?",
                "a": "First", "b": "Between left and right subtrees", "c": "Last", "d": "Randomly",
                "ans": "C", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "Post-order traversal order is Left Subtree -> Right Subtree -> Root."
            },
            {
                "sub": sub_cn, "top": top_cn_tcp, "cat": cat_gate,
                "text": "What is the primary function of the Port Number in UDP and TCP headers?",
                "a": "Identify the host machine on the WAN", "b": "Multiplex and demultiplex transport traffic to the correct application process", "c": "Encrypt payload packets", "d": "Perform cyclic redundancy checks",
                "ans": "B", "marks": 1.0, "neg": 0.33, "diff": "easy",
                "exp": "Port numbers identify the specific process or service on a host, enabling multiplexing and demultiplexing."
            },
            {
                "sub": sub_phy, "top": top_phy_thermo, "cat": cat_jee,
                "text": "According to Wien's Displacement Law, the peak radiation wavelength lambda_max of a blackbody is related to temperature T by:",
                "a": "lambda_max * T = constant", "b": "lambda_max / T = constant", "c": "lambda_max * T^4 = constant", "d": "lambda_max * T^2 = constant",
                "ans": "A", "marks": 4.0, "neg": 1.0, "diff": "easy",
                "exp": "Wien's law states lambda_max * T = b (approx 2.898 * 10^-3 m*K)."
            },
            {
                "sub": sub_chem, "top": top_chem_atomic, "cat": cat_jee,
                "text": "According to Hund's Rule of Maximum Multiplicity, electron pairing in degenerate subshells starts:",
                "a": "Immediately from the first orbital", "b": "Only after each available orbital contains one singly occupied electron with parallel spins", "c": "Randomly according to thermal noise", "d": "Only when magnetic field is applied",
                "ans": "B", "marks": 2.0, "neg": 0.5, "diff": "easy",
                "exp": "Hund's rule dictates that pairing in degenerate orbitals occurs only after every orbital is singly occupied with parallel spin."
            },
            {
                "sub": sub_bio, "top": top_bio_genetics, "cat": cat_neet,
                "text": "During which phase of meiosis does crossing over and genetic recombination between homologous chromosomes occur?",
                "a": "Leptotene", "b": "Pachytene", "c": "Diplotene", "d": "Diakinesis",
                "ans": "B", "marks": 4.0, "neg": 1.0, "diff": "medium",
                "exp": "Recombination nodules and crossing over between non-sister chromatids happen during the Pachytene stage of Prophase I."
            }
        ]

        print(f"Total question templates ready for seeding: {len(raw_questions)}")

        # Insert questions idempotently
        seeded_q_ids = []
        for q_dict in raw_questions:
            existing = db.query(Question).filter(
                Question.subject_id == q_dict["sub"].id,
                Question.question_text == q_dict["text"].strip()
            ).first()
            if not existing:
                q = Question(
                    subject_id=q_dict["sub"].id,
                    topic_id=q_dict["top"].id if q_dict.get("top") else None,
                    category_id=q_dict["cat"].id if q_dict.get("cat") else None,
                    question_text=q_dict["text"].strip(),
                    option_a=q_dict["a"].strip(),
                    option_b=q_dict["b"].strip(),
                    option_c=q_dict["c"].strip(),
                    option_d=q_dict["d"].strip(),
                    correct_option=q_dict["ans"],
                    explanation=q_dict.get("exp"),
                    marks=q_dict.get("marks", 1.0),
                    negative_marks=q_dict.get("neg", 0.0),
                    difficulty=q_dict.get("diff", "medium"),
                    is_active=True
                )
                db.add(q)
                db.flush()
                seeded_q_ids.append(q.id)
            else:
                seeded_q_ids.append(existing.id)

        db.commit()
        total_questions = db.query(Question).count()
        print(f"✅ Total Questions in Question Bank: {total_questions}")

        # -------------------------------------------------------------
        # 5. Examinations (Live, Future, Closed/Evaluated, and Private)
        # -------------------------------------------------------------
        now = datetime.now(timezone.utc)

        # Exam 1: GATE CSE Full Mock 2026 (Active & Live Now)
        exam_gate = db.query(Examination).filter(Examination.code == "GATE-CS-2026").first()
        if not exam_gate:
            exam_gate = Examination(
                title="GATE Computer Science All-India Mock 2026",
                code="GATE-CS-2026",
                description="Comprehensive mock covering Operating Systems, DBMS, Algorithms, and Networks.",
                category_id=cat_gate.id,
                subject_id=sub_os.id,
                duration_minutes=45,
                pass_percentage=33.3,
                start_time=now - timedelta(days=1),
                end_time=now + timedelta(days=5),
                is_active=True,
                is_published=True,
                is_assigned_only=False,
                shuffle_questions=True,
                result_release_policy="immediate"
            )
            db.add(exam_gate)
            db.flush()

            # Attach 15 GATE questions
            gate_questions = db.query(Question).filter(
                Question.subject_id.in_([sub_os.id, sub_dbms.id, sub_dsa.id, sub_cn.id])
            ).limit(15).all()

            total_m = 0.0
            for idx, q in enumerate(gate_questions, 1):
                db.add(ExaminationQuestion(
                    examination_id=exam_gate.id,
                    question_id=q.id,
                    marks=q.marks,
                    negative_marks=q.negative_marks,
                    question_order=idx
                ))
                total_m += q.marks
            exam_gate.total_marks = round(total_m, 2)
            db.commit()
            print(f"✅ Seeded Live Exam: '{exam_gate.title}' with {len(gate_questions)} questions ({exam_gate.total_marks} marks).")

        # Exam 2: JEE Advanced Physics & Chemistry Special (Scheduled Future)
        exam_jee = db.query(Examination).filter(Examination.code == "JEE-ADV-2026").first()
        if not exam_jee:
            exam_jee = Examination(
                title="JEE Advanced Physics & Chemistry Scholarship Test",
                code="JEE-ADV-2026",
                description="National scholarship test scheduled for next week. Registration open.",
                category_id=cat_jee.id,
                subject_id=sub_phy.id,
                duration_minutes=60,
                pass_percentage=40.0,
                start_time=now + timedelta(days=2),
                end_time=now + timedelta(days=7),
                is_active=True,
                is_published=True,
                is_assigned_only=False,
                shuffle_questions=True,
                result_release_policy="after_exam_end"
            )
            db.add(exam_jee)
            db.flush()

            jee_questions = db.query(Question).filter(
                Question.subject_id.in_([sub_phy.id, sub_chem.id])
            ).limit(10).all()

            total_m = 0.0
            for idx, q in enumerate(jee_questions, 1):
                db.add(ExaminationQuestion(
                    examination_id=exam_jee.id,
                    question_id=q.id,
                    marks=q.marks,
                    negative_marks=q.negative_marks,
                    question_order=idx
                ))
                total_m += q.marks
            exam_jee.total_marks = round(total_m, 2)
            db.commit()
            print(f"✅ Seeded Future Exam: '{exam_jee.title}' with {len(jee_questions)} questions.")

        # Exam 3: Campus Placement Aptitude Screening (Closed Exam with Pre-Seeded Result)
        exam_plac = db.query(Examination).filter(Examination.code == "CAMPUS-QA-01").first()
        if not exam_plac:
            exam_plac = Examination(
                title="Campus Placement Quantitative Assessment Batch 2026",
                code="CAMPUS-QA-01",
                description="Concluded company aptitude round with published analytics and rankings.",
                category_id=cat_placement.id,
                subject_id=sub_quant.id,
                duration_minutes=20,
                pass_percentage=50.0,
                start_time=now - timedelta(days=7),
                end_time=now - timedelta(days=2),
                is_active=True,
                is_published=True,
                is_assigned_only=False,
                shuffle_questions=False,
                result_release_policy="immediate"
            )
            db.add(exam_plac)
            db.flush()

            quant_questions = db.query(Question).filter(
                Question.subject_id == sub_quant.id
            ).limit(8).all()

            total_m = 0.0
            for idx, q in enumerate(quant_questions, 1):
                db.add(ExaminationQuestion(
                    examination_id=exam_plac.id,
                    question_id=q.id,
                    marks=q.marks,
                    negative_marks=q.negative_marks,
                    question_order=idx
                ))
                total_m += q.marks
            exam_plac.total_marks = round(total_m, 2)
            db.commit()

            # Pre-seed attempt & result for student1 (Alex Turner)
            attempt_alex = ExaminationAttempt(
                examination_id=exam_plac.id,
                student_id=s1.student_profile.id,
                started_at=now - timedelta(days=3),
                submitted_at=now - timedelta(days=3) + timedelta(minutes=15),
                server_deadline=now - timedelta(days=3) + timedelta(minutes=20),
                status="submitted",
                ip_address="127.0.0.1"
            )
            db.add(attempt_alex)
            db.flush()

            # Add answers (5 correct, 2 incorrect, 1 unattempted)
            correct_cnt = 0
            incorrect_cnt = 0
            obt_marks = 0.0

            for idx, q in enumerate(quant_questions):
                if idx < 5:  # 5 Correct answers
                    sel = q.correct_option
                    ans = StudentAnswer(
                        attempt_id=attempt_alex.id,
                        question_id=q.id,
                        selected_option=sel,
                        is_marked_for_review=False
                    )
                    correct_cnt += 1
                    obt_marks += q.marks
                    db.add(ans)
                elif idx < 7:  # 2 Incorrect answers
                    wrong_opt = "A" if q.correct_option != "A" else "B"
                    ans = StudentAnswer(
                        attempt_id=attempt_alex.id,
                        question_id=q.id,
                        selected_option=wrong_opt,
                        is_marked_for_review=False
                    )
                    incorrect_cnt += 1
                    obt_marks -= q.negative_marks
                    db.add(ans)
                # idx == 7 remains unattempted

            pct = max(0.0, round((obt_marks / exam_plac.total_marks) * 100, 2)) if exam_plac.total_marks > 0 else 0.0
            res = Result(
                attempt_id=attempt_alex.id,
                student_id=s1.student_profile.id,
                examination_id=exam_plac.id,
                total_questions=len(quant_questions),
                attempted_questions=7,
                correct_answers=correct_cnt,
                incorrect_answers=incorrect_cnt,
                unattempted_questions=1,
                total_marks=exam_plac.total_marks,
                obtained_marks=max(0.0, round(obt_marks, 2)),
                percentage=pct,
                is_passed=pct >= exam_plac.pass_percentage,
                evaluated_at=now - timedelta(days=3) + timedelta(minutes=15)
            )
            db.add(res)
            db.commit()
            print(f"✅ Seeded Closed Exam with Result: '{exam_plac.title}' (Alex Turner: {pct}%).")

        # Exam 4: Private Interview Assessment (is_assigned_only = True)
        exam_priv = db.query(Examination).filter(Examination.code == "PRIV-INV-01").first()
        if not exam_priv:
            exam_priv = Examination(
                title="Google / FAANG Technical Interview Screening (Assigned Only)",
                code="PRIV-INV-01",
                description="Private, assigned-only coding & algorithms assessment for shortlisted candidates.",
                category_id=cat_gate.id,
                subject_id=sub_dsa.id,
                duration_minutes=30,
                pass_percentage=60.0,
                start_time=now - timedelta(hours=1),
                end_time=now + timedelta(days=3),
                is_active=True,
                is_published=True,
                is_assigned_only=True,
                shuffle_questions=True,
                result_release_policy="immediate"
            )
            db.add(exam_priv)
            db.flush()

            priv_questions = db.query(Question).filter(
                Question.subject_id == sub_dsa.id
            ).limit(6).all()

            total_m = 0.0
            for idx, q in enumerate(priv_questions, 1):
                db.add(ExaminationQuestion(
                    examination_id=exam_priv.id,
                    question_id=q.id,
                    marks=q.marks,
                    negative_marks=q.negative_marks,
                    question_order=idx
                ))
                total_m += q.marks
            exam_priv.total_marks = round(total_m, 2)
            db.flush()

            # Assign student1 (Alex) and student2 (Sarah)
            db.add(ExamAssignment(examination_id=exam_priv.id, student_id=s1.student_profile.id))
            db.add(ExamAssignment(examination_id=exam_priv.id, student_id=s2.student_profile.id))
            db.commit()
            print(f"✅ Seeded Private Exam: '{exam_priv.title}' assigned to Alex Turner & Sarah Connor.")

        print("✨ Database Seeding Complete! All categories, subjects, topics, 100+ questions, and exams seeded successfully.")

    except Exception as exc:
        print(f"❌ Error during demo data seeding: {exc}")
        db.rollback()
        raise exc
    finally:
        db.close()


if __name__ == "__main__":
    seed_all()
