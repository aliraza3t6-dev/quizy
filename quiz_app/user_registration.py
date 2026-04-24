import mysql.connector as mycon
from mysql.connector import Error
import hashlib
from tkinter import messagebox

# ---------------- DATABASE CONNECTION ----------------
def connect_to_db():
    try:
       return mycon.connect(
    host="localhost",
    user="root",
    password="Root@123",
    database="sampleproject")
    except Error as e:
        messagebox.showerror("Database Error", str(e))
        return None

# ---------------- USER REGISTRATION ----------------
def register_user(name, email, password):

    # -------- BASIC VALIDATION --------
    if not name or not email or not password:
        messagebox.showerror("Error", "All fields are required.")
        return

    MIN_PASSWORD_LENGTH = 8
    if len(password) < MIN_PASSWORD_LENGTH:
        messagebox.showerror(
            "Error",
            f"Password must be at least {MIN_PASSWORD_LENGTH} characters long."
        )
        return

    try:
        hashed_password = hashlib.sha256(password.encode()).hexdigest()
        db = connect_to_db()
        if not db:
            return

        cur = db.cursor()

        # -------- DUPLICATE EMAIL CHECK --------
        cur.execute("SELECT email FROM user WHERE email=%s", (email,))
        if cur.fetchone():
            messagebox.showerror("Error", "Email already registered.")
            cur.close()
            db.close()
            return

        # -------- INSERT USER --------
        cur.execute("""
            INSERT INTO user (name, email, password, join_date)
            VALUES (%s, %s, %s, CURDATE())
        """, (name, email, hashed_password))

        db.commit()
        messagebox.showinfo("Success", "User registered successfully!")

        cur.close()
        db.close()

    except Error as e:
        messagebox.showerror("Error", str(e))
