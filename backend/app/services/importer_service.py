import re
import logging
from typing import List, Dict, Any, Tuple
import httpx
from bs4 import BeautifulSoup
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.question import Question
from app.models.subject import Subject

logger = logging.getLogger(__name__)

BASE_EXAMSIDE_URL = "https://questions.examside.com"

# Popular Pre-mapped Topics from ExamSIDE for Quick 1-Click Import
PRESET_TOPICS = {
    "Operating Systems - Deadlocks": "/past-years/gate/gate-cse/operating-systems/deadlocks",
    "Operating Systems - CPU Scheduling": "/past-years/gate/gate-cse/operating-systems/process-concepts-and-cpu-scheduling",
    "Operating Systems - Memory Management": "/past-years/gate/gate-cse/operating-systems/memory-management",
    "Operating Systems - Concurrency & Sync": "/past-years/gate/gate-cse/operating-systems/synchronization-and-concurrency",
    "Databases - Relational Model & SQL": "/past-years/gate/gate-cse/database-management-system/relational-model-and-algebra-and-calculus-and-sql",
    "Databases - Normalization & Functional Dependency": "/past-years/gate/gate-cse/database-management-system/functional-dependencies-and-normal-forms",
    "Databases - Transactions & Concurrency Control": "/past-years/gate/gate-cse/database-management-system/transactions-and-concurrency-control",
    "Data Structures - Trees & Binary Search Trees": "/past-years/gate/gate-cse/data-structures/trees",
    "Data Structures - Arrays, Stacks & Queues": "/past-years/gate/gate-cse/data-structures/arrays-stacks-and-queues",
    "Algorithms - Asymptotic Analysis & Recurrences": "/past-years/gate/gate-cse/algorithms/asymptotic-analysis-and-recurrence-relations",
    "Algorithms - Graph Algorithms": "/past-years/gate/gate-cse/algorithms/graph-algorithms",
    "Computer Networks - IP Addressing & Routing": "/past-years/gate/gate-cse/computer-networks/network-layer-and-routing",
    "Computer Networks - TCP, UDP & Transport Layer": "/past-years/gate/gate-cse/computer-networks/transport-layer",
    "Theory of Computation - Regular Expressions & Automata": "/past-years/gate/gate-cse/theory-of-computation/finite-automata-and-regular-language",
    "General Aptitude - Quantitative Aptitude": "/past-years/gate/gate-cse/general-aptitude/quantitative-aptitude"
}


def parse_single_question_page(html_content: str) -> Dict[str, Any]:
    """Parses statement, options A-D, correct option, marks, penalty, and explanation from an individual ExamSIDE question page."""
    soup = BeautifulSoup(html_content, "html.parser")

    # 1. Statement
    stmt_el = soup.find("div", class_="q-body")
    if not stmt_el:
        stmt_el = soup.find(class_=lambda c: c and ("statement" in c.lower() or "q-prose" in c.lower()))
    
    if not stmt_el:
        return None

    question_text = stmt_el.get_text(separator=" ").strip()
    if not question_text or len(question_text) < 5:
        return None

    # 2. Options
    options_map = {}
    correct_opt = None

    for opt_el in soup.find_all(class_="option"):
        badge = opt_el.find(class_="option-badge")
        content = opt_el.find(class_="option-content")
        tag = opt_el.find(class_="option-tag")

        if badge and content:
            letter = badge.get_text().strip().upper()
            if letter in ["A", "B", "C", "D"]:
                text = content.get_text(separator=" ").strip()
                options_map[letter] = text
                if tag and "correct" in tag.get_text().lower():
                    if not correct_opt:
                        correct_opt = letter

    # Must have 4 options
    if len(options_map) < 4:
        return None

    # Fallback to 'A' if correct option wasn't explicitly tagged
    if not correct_opt:
        correct_opt = "A"

    # 3. Marks & Negative Marks
    marks = 1.0
    negative_marks = 0.0

    head_el = soup.find("header", class_="q-head")
    if head_el:
        head_text = head_el.get_text()
        m_pos = re.search(r"\+(\d+(?:\.\d+)?)", head_text)
        if m_pos:
            marks = float(m_pos.group(1))

        m_neg = re.search(r"[-−](\d+(?:\.\d+)?)", head_text)
        if m_neg:
            negative_marks = float(m_neg.group(1))

    # Difficulty heuristic
    if marks >= 2.0:
        difficulty = "hard" if marks > 2.0 else "medium"
    else:
        difficulty = "easy"

    # 4. Explanation
    explanation = None
    res_div = soup.find(class_="q-result")
    if res_div:
        exp_text = res_div.get_text(separator=" ").strip()
        # Clean prefix "Explanation"
        if exp_text.lower().startswith("explanation"):
            exp_text = exp_text[11:].strip()
        explanation = exp_text if len(exp_text) > 10 else None

    return {
        "question_text": question_text,
        "option_a": options_map["A"],
        "option_b": options_map["B"],
        "option_c": options_map["C"],
        "option_d": options_map["D"],
        "correct_option": correct_opt,
        "marks": marks,
        "negative_marks": negative_marks,
        "difficulty": difficulty,
        "explanation": explanation
    }


def fetch_and_import_examside_questions(
    db: Session,
    subject_id: int,
    topic_url_or_path: str,
    max_questions: int = 10,
    creator_id: int = None
) -> Tuple[int, List[Dict[str, Any]]]:
    """
    Crawls topic page, discovers individual question links, parses questions,
    and inserts them directly into the local database under subject_id.
    """
    subject = db.query(Subject).filter(Subject.id == subject_id).first()
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Subject ID {subject_id} not found."
        )

    # Normalize URL
    path = topic_url_or_path.strip()
    if path.startswith("http"):
        # Extract relative path or keep full
        url = path
    else:
        if not path.startswith("/"):
            path = "/" + path
        url = f"{BASE_EXAMSIDE_URL}{path}"

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    }

    try:
        with httpx.Client(timeout=15.0, headers=headers, follow_redirects=True) as client:
            resp = client.get(url)
            if resp.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Failed to fetch topic page from ExamSIDE (HTTP {resp.status_code})."
                )

            soup = BeautifulSoup(resp.text, "html.parser")
            
            # Find question links in preview-list
            question_links = []
            preview_lists = soup.find_all("div", class_="preview-list")
            for pl in preview_lists:
                for a in pl.find_all("a", href=True):
                    href = a["href"]
                    if "/question/" in href:
                        if not href.startswith("http"):
                            href = f"{BASE_EXAMSIDE_URL}{href}"
                        if href not in question_links:
                            question_links.append(href)

            if not question_links:
                # Fallback: scan any links matching /past-years/gate/question/
                for a in soup.find_all("a", href=True):
                    href = a["href"]
                    if "/question/" in href:
                        if not href.startswith("http"):
                            href = f"{BASE_EXAMSIDE_URL}{href}"
                        if href not in question_links:
                            question_links.append(href)

            if not question_links:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="No question links found on the specified ExamSIDE topic page."
                )

            # Limit target count
            links_to_fetch = question_links[:max_questions]
            imported_records = []

            for q_link in links_to_fetch:
                try:
                    q_resp = client.get(q_link)
                    if q_resp.status_code != 200:
                        continue

                    parsed_data = parse_single_question_page(q_resp.text)
                    if not parsed_data:
                        continue

                    # Check for duplicate in DB
                    existing = db.query(Question).filter(
                        Question.subject_id == subject.id,
                        Question.question_text == parsed_data["question_text"]
                    ).first()

                    if existing:
                        continue

                    new_q = Question(
                        subject_id=subject.id,
                        category_id=subject.category_id,
                        question_text=parsed_data["question_text"],
                        option_a=parsed_data["option_a"],
                        option_b=parsed_data["option_b"],
                        option_c=parsed_data["option_c"],
                        option_d=parsed_data["option_d"],
                        correct_option=parsed_data["correct_option"],
                        marks=parsed_data["marks"],
                        negative_marks=parsed_data["negative_marks"],
                        difficulty=parsed_data["difficulty"],
                        explanation=parsed_data["explanation"],
                        is_active=True,
                        created_by=creator_id
                    )
                    db.add(new_q)
                    db.flush()

                    imported_records.append({
                        "id": new_q.id,
                        "question_text": new_q.question_text[:80] + "...",
                        "marks": new_q.marks,
                        "difficulty": new_q.difficulty,
                        "correct_option": new_q.correct_option
                    })

                except Exception as inner_e:
                    logger.warning("Error importing individual question from %s: %s", q_link, inner_e)
                    continue

            db.commit()
            return len(imported_records), imported_records

    except HTTPException:
        raise
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error connecting to ExamSIDE: {str(exc)}"
        )
