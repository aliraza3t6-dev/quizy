"""QuizPro desktop UI.

This module contains only Tkinter widgets and screen navigation. Database work
is delegated to ``AuthService`` and ``QuizService``.
"""
from __future__ import annotations

import random
import tkinter as tk
from tkinter import messagebox, ttk

from Quiz import QuizService
from database import Database
from user_registration import AuthService



SUBJECTS = ("python",)
QUIZ_TYPES = ("MCQs", "True/False", "Fill in the Blank")


class QuizApp(tk.Tk):
    """The presentation layer for the QuizPro application."""

    BG = "#f4f7fb"; CARD = "#ffffff"; NAVY = "#14213d"
    BLUE = "#2563eb"; TEXT = "#172033"; MUTED = "#64748b"

    def __init__(self):
        """Initialise the window, connect services, then show the welcome page."""
        super().__init__()
        self.title("QuizPro | Learning & Assessment")
        self.geometry("960x680")
        self.minsize(820, 580)
        self.configure(bg=self.BG)
        self._configure_styles()

        # Create service objects once; the UI never executes SQL directly.
        database = Database()
        try:
            database.setup()
        except Exception as error:
            messagebox.showerror("MySQL connection failed", self._database_error(error))
            self.destroy()
            return
        self.auth = AuthService(database)
        self.quiz_service = QuizService(database)
        self.user = None
        self.quiz_rows = []
        self.question_index = 0
        self.score = 0
        self.show_welcome()

    @staticmethod
    def _database_error(error: Exception) -> str:
        """Show actionable local-development help when MySQL is unavailable."""
        return (
            "Could not connect to MySQL. Check that the MySQL service is running\n"
            "and that localhost:3306, root, and the password are correct.\n\n"
            f"Details: {error}"
        )

    def _configure_styles(self):
        """Configure the few shared button styles used across all screens."""
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Primary.TButton", font=("Segoe UI", 11, "bold"), padding=(18, 10), background=self.BLUE, foreground="white")
        style.map("Primary.TButton", background=[("active", "#1d4ed8")])
        style.configure("Secondary.TButton", font=("Segoe UI", 10), padding=(14, 8))

    # ----- Shared page helpers -------------------------------------------------
    def _page(self, title: str, subtitle: str = "") -> tk.Frame:
        """Clear the window and create one consistent page card."""
        for child in self.winfo_children():
            child.destroy()
        header = tk.Frame(self, bg=self.NAVY, height=104)
        header.pack(fill="x"); header.pack_propagate(False)
        tk.Label(header, text="QuizPro", font=("Segoe UI", 25, "bold"), bg=self.NAVY, fg="white").pack(anchor="w", padx=42, pady=(16, 0))
        tk.Label(header, text=f"{title}{'  |  ' + subtitle if subtitle else ''}", font=("Segoe UI", 11), bg=self.NAVY, fg="#cbd5e1").pack(anchor="w", padx=44)
        body = tk.Frame(self, bg=self.BG); body.pack(fill="both", expand=True, padx=42, pady=30)
        card = tk.Frame(body, bg=self.CARD, highlightbackground="#dbe3ef", highlightthickness=1)
        card.pack(fill="both", expand=True)
        return card

    def _center_box(self, card: tk.Frame, width: int | None = None) -> tk.Frame:
        """Create a centered container for forms and menu buttons."""
        box = tk.Frame(card, bg=self.CARD)
        box.place(relx=.5, rely=.5, anchor="center", width=width)
        return box

    # ----- Authentication screens ---------------------------------------------
    def show_welcome(self):
        card = self._page("Learn confidently. Test yourself. Track progress.")
        box = self._center_box(card)
        tk.Label(box, text="Your personal quiz workspace", font=("Segoe UI", 25, "bold"), bg=self.CARD, fg=self.TEXT).pack(pady=(0, 10))
        tk.Label(box, text="Study, test your understanding, and track every attempt.", font=("Segoe UI", 12), bg=self.CARD, fg=self.MUTED).pack()
        actions = tk.Frame(box, bg=self.CARD); actions.pack(pady=36)
        ttk.Button(actions, text="Create account", style="Primary.TButton", command=self.show_register).grid(row=0, column=0, padx=7)
        ttk.Button(actions, text="Sign in", style="Secondary.TButton", command=self.show_login).grid(row=0, column=1, padx=7)

    def _auth_form(self, title, fields, submit_text, callback):
        card = self._page(title); box = self._center_box(card, 420)
        tk.Label(box, text=title, font=("Segoe UI", 23, "bold"), bg=self.CARD, fg=self.TEXT).pack(pady=(0, 15))
        entries = []
        for label, secret in fields:
            tk.Label(box, text=label, font=("Segoe UI", 10, "bold"), bg=self.CARD, fg=self.TEXT).pack(anchor="w", pady=(9, 4))
            entry = ttk.Entry(box, width=42, show="*" if secret else "")
            entry.pack(ipady=7); entries.append(entry)
        ttk.Button(box, text=submit_text, style="Primary.TButton", command=lambda: callback(*[item.get().strip() for item in entries])).pack(fill="x", pady=(23, 8))
        ttk.Button(box, text="Back", style="Secondary.TButton", command=self.show_welcome).pack(fill="x")
        entries[0].focus()

    def show_register(self):
        """Display the account-creation form."""
        self._auth_form("Create your account", (("Name", False), ("Email", False), ("Password (minimum 8 characters)", True)), "Create account", self.register)

    def show_login(self):
        """Display the sign-in form."""
        self._auth_form("Welcome back", (("Email", False), ("Password", True)), "Sign in", self.login)
    def register(self, name, email, password):
        """Submit registration details to the authentication service."""
        ok, message = self.auth.register(name, email, password)
        (messagebox.showinfo if ok else messagebox.showerror)("QuizPro", message)
        if ok: self.show_login()
    def login(self, email, password):
        """Authenticate the user and open the dashboard when successful."""
        self.user = self.auth.login(email, password)
        if self.user: self.dashboard()
        else: messagebox.showerror("Sign in failed", "Email or password is incorrect.")

    # ----- Dashboard and quiz flow --------------------------------------------
    def dashboard(self):
        """Show the signed-in user's main navigation menu."""
        card = self._page(f"Welcome, {self.user['name']}", "Choose what you would like to do")
        box = self._center_box(card)
        for label, action, primary in (("Start a quiz", self.subjects, True), ("Study notes", self.notes, False), ("My progress", self.progress, False), ("Send feedback", self.feedback, False), ("Sign out", self.show_welcome, False)):
            ttk.Button(box, text=label, command=action, style="Primary.TButton" if primary else "Secondary.TButton", width=30).pack(pady=5)

    def subjects(self):
        """Show subjects available for a new quiz."""
        self._choice_screen("Select a subject", "Choose a subject for your quiz", SUBJECTS, self.types, self.dashboard)

    def types(self, subject):
        """Show available quiz types for the selected subject."""
        self._choice_screen(subject, "Select quiz type", QUIZ_TYPES, lambda quiz_type: self.start_quiz(subject, quiz_type), self.subjects)

    def _choice_screen(self, title, subtitle, options, callback, back):
        """Render a reusable selection screen with a back action."""
        card = self._page(title, subtitle); box = self._center_box(card)
        for option in options: ttk.Button(box, text=option, style="Primary.TButton", width=34, command=lambda value=option: callback(value)).pack(pady=6)
        ttk.Button(box, text="Back", style="Secondary.TButton", width=34, command=back).pack(pady=(16, 0))

    def start_quiz(self, subject, quiz_type):
        """Load the selected MySQL question set and reset quiz state."""
        self.quiz_rows = self.quiz_service.questions(subject, quiz_type)
        self.question_index = self.score = 0; self.subject = subject; self.quiz_type = quiz_type
        if self.quiz_rows: self.show_question()
        else: messagebox.showinfo("No questions", "No questions are available for this quiz yet.")

    def show_question(self):
        """Render the current question and its input controls."""
        row = self.quiz_rows[self.question_index]
        card = self._page(self.subject, f"{self.quiz_type} | Question {self.question_index + 1} of {len(self.quiz_rows)}")
        tk.Label(card, text=f"Score: {self.score}", font=("Segoe UI", 11, "bold"), bg=self.CARD, fg="#16a34a").pack(anchor="ne", padx=42, pady=(24, 0))
        tk.Label(card, text=row["question"], font=("Segoe UI", 20, "bold"), bg=self.CARD, fg=self.TEXT, wraplength=720, justify="left").pack(anchor="w", padx=42, pady=(35, 24))
        self.answer = tk.StringVar(); answers = tk.Frame(card, bg=self.CARD); answers.pack(fill="x", padx=42)
        if self.quiz_type == "Fill in the Blank":
            ttk.Entry(answers, textvariable=self.answer, font=("Segoe UI", 13)).pack(fill="x", ipady=9)
        else:
            options = ["True", "False"] if self.quiz_type == "True/False" else [row["option_a"], row["option_b"], row["answer"]]
            random.shuffle(options)
            for option in options: ttk.Radiobutton(answers, text=option, value=option, variable=self.answer).pack(anchor="w", pady=7)
        actions = tk.Frame(card, bg=self.CARD); actions.pack(fill="x", padx=42, pady=30)
        ttk.Button(actions, text="Finish quiz", style="Secondary.TButton", command=self.finish_quiz).pack(side="left")
        ttk.Button(actions, text="Submit answer", style="Primary.TButton", command=self.submit_answer).pack(side="right")

    def submit_answer(self):
        """Score the current answer and move to the next question."""
        answer = self.answer.get().strip()
        if not answer: messagebox.showwarning("Answer required", "Select or enter an answer before continuing."); return
        row = self.quiz_rows[self.question_index]; correct = answer.casefold() == row["answer"].strip().casefold()
        if correct: self.score += 10
        messagebox.showinfo("Correct!" if correct else "Not quite", "Great work." if correct else f"Correct answer: {row['answer']}\n\n{row['explanation']}")
        self.question_index += 1
        self.show_question() if self.question_index < len(self.quiz_rows) else self.finish_quiz()

    def finish_quiz(self):
        """Persist the completed attempt in MySQL and return to dashboard."""
        if self.quiz_rows:
            total = len(self.quiz_rows)
            self.quiz_service.save_attempt(self.user["id"], self.subject, self.quiz_type, self.score, total)
            self.quiz_rows = []
            messagebox.showinfo("Quiz complete", f"Score: {self.score}/{total * 10}\nAccuracy: {round(self.score / (total * 10) * 100)}%\n\nYour attempt has been saved.")
        self.dashboard()

    # ----- Notes, progress, and feedback --------------------------------------
    def notes(self):
        """Show subjects that have database-backed study notes."""
        self._choice_screen("Study notes", "Select a subject to revise", SUBJECTS, self.lesson, self.dashboard)

    def lesson(self, subject):
        """Fetch and display the selected subject's note sections."""
        note = self.quiz_service.study_note(subject)
        if not note: messagebox.showinfo("No notes", f"Study notes for {subject} are not available yet."); return
        card = self._page(subject, "Revision notes")
        tk.Label(card, text=note["overview"], font=("Segoe UI", 13), bg=self.CARD, fg=self.MUTED, wraplength=760, justify="left").pack(anchor="w", padx=42, pady=(26, 12))
        for heading, content in note["sections"]:
            tk.Label(card, text=heading, font=("Segoe UI", 14, "bold"), bg=self.CARD, fg=self.BLUE).pack(anchor="w", padx=42, pady=(12, 3))
            tk.Label(card, text=content, font=("Segoe UI", 11), bg=self.CARD, fg=self.TEXT, wraplength=760, justify="left").pack(anchor="w", padx=42)
        ttk.Button(card, text="Back to subjects", style="Secondary.TButton", command=self.notes).pack(side="bottom", pady=18)

    def progress(self):
        """Display completed-attempt statistics for the signed-in user."""
        overall, subjects, history = self.quiz_service.progress(self.user["id"]); card = self._page("My progress", "Your personal learning record")
        accuracy = round(overall["points"] / (overall["questions"] * 10) * 100) if overall["questions"] else 0
        tk.Label(card, text=f"Quizzes: {overall['attempts']}     Questions: {overall['questions']}     Accuracy: {accuracy}%", font=("Segoe UI", 13, "bold"), bg=self.CARD, fg=self.BLUE).pack(anchor="w", padx=42, pady=(28, 12))
        for item in subjects: tk.Label(card, text=f"{item['subject']} | {round(item['points'] / (item['questions'] * 10) * 100)}% accuracy | {item['attempts']} attempt(s)", font=("Segoe UI", 11), bg=self.CARD, fg=self.TEXT).pack(anchor="w", padx=42, pady=3)
        tk.Label(card, text="Recent attempts", font=("Segoe UI", 14, "bold"), bg=self.CARD, fg=self.TEXT).pack(anchor="w", padx=42, pady=(18, 5))
        for item in history[:8]: tk.Label(card, text=f"{item['subject']} | {item['quiz_type']} | {item['score']}/{item['total'] * 10} | {str(item['created_at'])[:16]}", font=("Segoe UI", 10), bg=self.CARD, fg=self.MUTED).pack(anchor="w", padx=42, pady=2)
        ttk.Button(card, text="Back", style="Secondary.TButton", command=self.dashboard).pack(side="bottom", pady=16)

    def feedback(self):
        """Display a form that stores user feedback in MySQL."""
        card = self._page("Feedback", "Your feedback helps improve QuizPro"); box = self._center_box(card, 600)
        text = tk.Text(box, height=8, font=("Segoe UI", 11), wrap="word"); text.pack(fill="x")
        def save():
            message = text.get("1.0", "end").strip()
            if not message: messagebox.showwarning("Feedback required", "Please write feedback before submitting."); return
            self.quiz_service.save_feedback(self.user["id"], message); messagebox.showinfo("Thank you", "Your feedback was submitted."); self.dashboard()
        ttk.Button(box, text="Submit feedback", style="Primary.TButton", command=save).pack(fill="x", pady=(17, 8))
        ttk.Button(box, text="Back", style="Secondary.TButton", command=self.dashboard).pack(fill="x")


if __name__ == "__main__":
    QuizApp().mainloop()
