import tkinter as tk
from tkinter import messagebox
import mysql.connector as mycon
from mysql.connector import Error
import random
from PIL import Image, ImageTk

# ---------------- DATABASE ----------------
def connect_to_db():
    try:
        return mycon.connect(
            host="localhost",
            user="root",
            password="Root@123S",
            database="sampleproject"
        )
    except Error as e:
        messagebox.showerror("DB Error", str(e))
        return None

# ---------------- FETCH QUESTIONS ----------------
def fetch_questions(topic, level, quiz_type):
    db = connect_to_db()
    if db:
        cur = db.cursor()
        cur.execute("""
            SELECT question_text, option1, option2, correct_answer, explanation
            FROM questions
            WHERE category=%s AND level=%s AND quiz_type=%s
        """, (topic, level, quiz_type))
        data = cur.fetchall()
        cur.close()
        db.close()
        return data

# ---------------- SAVE SCORE ----------------
def save_score(score, username, subject, quiz_type, level):
    db = connect_to_db()
    if db:
        cur = db.cursor()
        cur.execute("""
            INSERT INTO leaderboard (score, USERNAME, sub, qt, level)
            VALUES (%s,%s,%s,%s,%s)
        """, (score, username, subject, quiz_type, level))
        db.commit()
        cur.close()
        db.close()

# ---------------- COUNTDOWN TIMER ----------------
def countdown_timer(canvas, seconds, callback):
    lbl = tk.Label(canvas, font=("Helvetica", 18), bg="white")
    canvas.create_window(750, 30, window=lbl, tags="widgets")

    def tick(t):
        if t >= 0:
            lbl.config(text=f"Time Left: {t}s")
            canvas.after(1000, tick, t - 1)
        else:
            messagebox.showinfo("Time Up", "Next Question")
            callback()

    tick(seconds)

# ---------------- MAIN QUIZ ----------------
def start_quizz(topic, quiz_type, level=1, coustmer=None):

    quiz_window = tk.Toplevel()
    quiz_window.title(f"{topic} Quiz | {quiz_type} | Level {level}")
    quiz_window.geometry("1000x800")

    # ---------- BACKGROUND ----------
    bg_img = Image.open("img.png").resize((1000, 800))
    bg_photo = ImageTk.PhotoImage(bg_img)
    quiz_window.bg_ref = bg_photo

    canvas = tk.Canvas(quiz_window, width=1000, height=800, highlightthickness=0)
    canvas.pack(fill="both", expand=True)
    canvas.create_image(0, 0, image=bg_photo, anchor="nw")

    # ---------- STATE ----------
    questions = fetch_questions(topic, level, quiz_type)
    score = 0
    q_index = 0

    score_lbl = tk.Label(quiz_window, text="Score: 0", font=("Helvetica", 18), bg="white")
    canvas.create_window(750, 70, window=score_lbl)

    def quit_quiz():
        if messagebox.askyesno("Quit", "Quit quiz?"):
            save_score(score, coustmer, topic, quiz_type, level)
            quiz_window.destroy()

    quit_btn = tk.Button(quiz_window, text="QUIT", font=("Helvetica", 14), command=quit_quiz)
    canvas.create_window(750, 110, window=quit_btn)

    # ---------- NEXT QUESTION ----------
    def next_question():
        nonlocal q_index, score
        canvas.delete("widgets")

        if q_index >= len(questions):
            save_score(score, coustmer, topic, quiz_type, level)
            pass_mark = 50 if quiz_type == "MCQs" else 30

            if score >= pass_mark and level < 5:
                messagebox.showinfo("Level Up", f"Passed Level {level}")
                quiz_window.destroy()
                start_quizz(topic, quiz_type, level + 1, coustmer)
            else:
                messagebox.showinfo("Quiz Finished", f"Final Score: {score}")
                quiz_window.destroy()
            return

        q, o1, o2, correct, exp = questions[q_index]
        q_index += 1

        q_lbl = tk.Label(
            quiz_window, text=q, font=("Helvetica", 20),
            bg="white", wraplength=700, justify="center"
        )
        canvas.create_window(500, 200, window=q_lbl, tags="widgets")

        def check_answer(ans):
            nonlocal score
            if ans.strip().lower() == correct.lower():
                score += 10
                messagebox.showinfo("Correct", "Correct Answer!")
            else:
                messagebox.showerror("Wrong", f"Correct: {correct}\n\n{exp}")
            score_lbl.config(text=f"Score: {score}")
            next_question()

        if quiz_type in ("MCQs", "True/False"):
            options = [o1, o2, correct]
            random.shuffle(options)
            y = 300
            for opt in options:
                btn = tk.Button(
                    quiz_window, text=opt, font=("Helvetica", 15),
                    command=lambda o=opt: check_answer(o)
                )
                canvas.create_window(500, y, window=btn, tags="widgets")
                y += 50
        else:
            entry = tk.Entry(quiz_window, font=("Helvetica", 15))
            canvas.create_window(500, 300, window=entry, tags="widgets")

            submit = tk.Button(
                quiz_window, text="Submit", font=("Helvetica", 15),
                command=lambda: check_answer(entry.get())
            )
            canvas.create_window(500, 350, window=submit, tags="widgets")

        countdown_timer(canvas, 120, next_question)

    if not questions:
        messagebox.showinfo("No Questions", "Questions not available")
        quiz_window.destroy()
    else:
        next_question()
