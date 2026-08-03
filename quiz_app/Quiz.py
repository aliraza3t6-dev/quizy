"""Quiz, study-note, feedback, and progress services backed by MySQL."""
from __future__ import annotations

import random

from database import Database


class QuizService:
    """Keeps all quiz-related SQL outside the Tkinter UI."""
    def __init__(self, database: Database):
        """Receive the shared database gateway from application startup."""
        self.database = database

    def questions(self, subject: str, quiz_type: str) -> list[dict]:
        """Fetch and randomise the selected quiz questions from MySQL."""
        with self.database.cursor(dictionary=True) as (_, cursor):
            # Map the database column names to the simpler keys used by the UI.
            cursor.execute("""
    SELECT
        question_text AS question,
        option1 AS option_a,
        option2 AS option_b,
        correct_answer AS answer,
        explanation,
        category,
        level,
        quiz_type,
        subject
    FROM questions
    WHERE subject=%s AND quiz_type=%s
""", (subject, quiz_type))
            rows = cursor.fetchall()
        random.shuffle(rows)
        return rows

    def study_note(self, subject: str) -> dict | None:
        """Fetch ordered note sections for one subject from MySQL."""
        with self.database.cursor(dictionary=True) as (_, cursor):
            cursor.execute("SELECT overview, heading, content FROM study_notes WHERE subject=%s ORDER BY section_order", (subject,))
            rows = cursor.fetchall()
        if not rows:
            return None
        return {"overview": rows[0]["overview"], "sections": [(row["heading"], row["content"]) for row in rows]}

    def save_attempt(self, user_id: int, subject: str, quiz_type: str, score: int, total: int) -> None:
        """Store one completed quiz attempt."""
        with self.database.cursor() as (_, cursor):
            cursor.execute("INSERT INTO attempts(user_id,subject,quiz_type,score,total) VALUES(%s,%s,%s,%s,%s)", (user_id, subject, quiz_type, score, total))

    def save_feedback(self, user_id: int, message: str) -> None:
        """Store feedback submitted by the signed-in user."""
        with self.database.cursor() as (_, cursor):
            cursor.execute("INSERT INTO feedback(user_id,message) VALUES(%s,%s)", (user_id, message))

    def progress(self, user_id: int) -> tuple[dict, list[dict], list[dict]]:
        """Return aggregate progress, subject totals, and recent attempts."""
        with self.database.cursor(dictionary=True) as (_, cursor):
            cursor.execute("SELECT COUNT(*) attempts, COALESCE(SUM(score),0) points, COALESCE(SUM(total),0) questions FROM attempts WHERE user_id=%s", (user_id,))
            overall = cursor.fetchone()
            cursor.execute("SELECT subject, COUNT(*) attempts, SUM(score) points, SUM(total) questions FROM attempts WHERE user_id=%s GROUP BY subject ORDER BY subject", (user_id,))
            by_subject = cursor.fetchall()
            cursor.execute("SELECT subject,quiz_type,score,total,created_at FROM attempts WHERE user_id=%s ORDER BY created_at DESC,id DESC LIMIT 30", (user_id,))
            history = cursor.fetchall()
        return overall, by_subject, history
