import mysql.connector as mycon
from mysql.connector import Error
import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk
import hashlib

from user_registration import register_user
from Quiz import *

# ---------------- DATABASE ----------------
def connect_to_db():
    try:
        return mycon.connect(
            host="localhost",
            user="root",
            password="Root@123",
            database="sampleproject"
        )
    except Error as e:
        messagebox.showerror("DB Error", str(e))
        return None

# ---------------- COMMON BG IMAGE LOADER ----------------
def load_bg(parent, path):
    img = Image.open(path)
    img = img.resize((1000, 800))
    photo = ImageTk.PhotoImage(img)
    lbl = tk.Label(parent, image=photo)
    lbl.image = photo
    lbl.place(relwidth=1, relheight=1)
    return photo

# ---------------- CLEAR SCREEN ----------------
def clear_screen():
    for w in main_window.winfo_children():
        w.destroy()

# ---------------- FEEDBACK ----------------
def submit_feedback(username, feedback_text):
    db = connect_to_db()
    if db:
        cur = db.cursor()
        cur.execute(
            "INSERT INTO feedbacks (user_name, feedback_text) VALUES (%s,%s)",
            (username, feedback_text)
        )
        db.commit()
        cur.close()
        db.close()
        messagebox.showinfo("Success", "Feedback Submitted")

def show_feedback_screen():
    clear_screen()
    global bg_fb
    bg_fb = load_bg(main_window, "img.png")

    tk.Label(main_window, text="FEEDBACK", font=("Helvetica", 40, "bold"), bg="silver").pack(pady=20)

    ttk.Label(main_window, text="USER NAME").pack()
    name = ttk.Entry(main_window, width=40)
    name.pack(pady=5)

    ttk.Label(main_window, text="FEEDBACK").pack()
    feed = ttk.Entry(main_window, width=40)
    feed.pack(pady=5)

    ttk.Button(main_window, text="SUBMIT",
               command=lambda: submit_feedback(name.get(), feed.get())).pack(pady=10)
    ttk.Button(main_window, text="BACK",
               command=lambda: choose(None)).pack()

# ---------------- LEARN ----------------
def fetch_notes(sub):
    db = connect_to_db()
    if db:
        cur = db.cursor()
        cur.execute("SELECT note_text FROM learn WHERE category=%s", (sub,))
        data = cur.fetchall()
        cur.close()
        db.close()
        return data

def show_notes_screen(subject):
    clear_screen()
    global bg_notes
    bg_notes = load_bg(main_window, "img.png")

    tk.Label(main_window, text="NOTES", font=("Helvetica", 40, "bold"), bg="silver").pack(pady=10)

    frame = tk.Frame(main_window)
    frame.pack(fill="both", expand=True)

    canvas = tk.Canvas(frame)
    scroll = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
    inner = tk.Frame(canvas)

    inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=inner, anchor="nw")
    canvas.configure(yscrollcommand=scroll.set)

    canvas.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")

    notes = fetch_notes(subject)
    for n in notes:
        tk.Label(inner, text=n[0], font=("Arial", 14), wraplength=900).pack(pady=5)

    ttk.Button(main_window, text="BACK", command=show_learn_screen).pack(pady=10)

def show_learn_screen():
    clear_screen()
    global bg_learn
    bg_learn = load_bg(main_window, "img.png")

    tk.Label(main_window, text="LEARN", font=("Helvetica", 40, "bold"), bg="silver").pack(pady=20)

    for s in ["SCIENCE", "MATH", "COMPUTER SCIENCE", "SOCIAL SCIENCE"]:
        ttk.Button(main_window, text=s,
                   command=lambda x=s: show_notes_screen(x),
                   width=40).pack(pady=5)

    ttk.Button(main_window, text="BACK", command=lambda: choose(None)).pack(pady=20)

# ---------------- LOGIN ----------------
def login_user(email, password):
    hashed = hashlib.sha256(password.encode()).hexdigest()
    db = connect_to_db()
    if db:
        cur = db.cursor()
        cur.execute("SELECT name FROM user WHERE email=%s AND password=%s",
                    (email, hashed))
        user = cur.fetchone()
        cur.close()
        db.close()
        if user:
            messagebox.showinfo("Success", "Login Successful")
            choose(user[0])
        else:
            messagebox.showerror("Error", "Invalid Credentials")

def show_login_screen():
    clear_screen()
    global bg_login
    bg_login = load_bg(main_window, "img.png")

    tk.Label(main_window, text="LOGIN", font=("Helvetica", 40, "bold"), bg="silver").pack(pady=20)

    email = ttk.Entry(main_window, width=40)
    email.pack(pady=5)
    password = ttk.Entry(main_window, show="*", width=40)
    password.pack(pady=5)

    ttk.Button(main_window, text="LOGIN",
               command=lambda: login_user(email.get(), password.get())).pack(pady=10)
    ttk.Button(main_window, text="BACK", command=show_start_screen).pack()

# ---------------- REGISTER ----------------
def show_register_screen():
    clear_screen()
    global bg_reg
    bg_reg = load_bg(main_window, "img.png")

    tk.Label(main_window, text="REGISTER", font=("Helvetica", 40, "bold"), bg="silver").pack(pady=20)

    name = ttk.Entry(main_window, width=40)
    email = ttk.Entry(main_window, width=40)
    pwd = ttk.Entry(main_window, show="*", width=40)

    for w in (name, email, pwd):
        w.pack(pady=5)

    ttk.Button(main_window, text="REGISTER",
               command=lambda: register_user(name.get(), email.get(), pwd.get())).pack(pady=10)
    ttk.Button(main_window, text="BACK", command=show_start_screen).pack()

# ---------------- MAIN MENU ----------------
def choose(user):
    clear_screen()
    global bg_choose
    bg_choose = load_bg(main_window, "img.png")

    tk.Label(main_window, text="CHOOSE YOUR WAY",
             font=("Helvetica", 40, "bold"), bg="silver").pack(pady=20)

    ttk.Button(main_window, text="LEARN", command=show_learn_screen, width=40).pack(pady=5)
    ttk.Button(main_window, text="QUIZ", command= show_topic_selection_screen(user), width=40).pack(pady=5)
    ttk.Button(main_window, text="LEADERBOARD", command= show_leaderboard_screen(user), width=40).pack(pady=5)
    ttk.Button(main_window, text="FEEDBACK", command=show_feedback_screen, width=40).pack(pady=5)
    ttk.Button(main_window, text="BACK", command=show_login_screen).pack(pady=20)

# ---------------- START SCREEN ----------------
def show_start_screen():
    clear_screen()

    global bg_start
    bg_start = load_bg(main_window, "img.png")

    title = tk.Label(
        main_window,
        text="USER AUTHENTICATION",
        font=("Times New Roman", 40, "bold"),
        bg="silver",
        fg="black"
    )
    title.place(relx=0.5, rely=0.35, anchor="center")

    btn_register = tk.Button(
        main_window,
        text="REGISTER",
        command=show_register_screen,
        font=("Times New Roman", 25, "bold"),
        bg="silver",
        fg="gold",
        width=20
    )
    btn_register.place(relx=0.5, rely=0.55, anchor="center")

    btn_login = tk.Button(
        main_window,
        text="LOGIN",
        command=show_login_screen,
        font=("Times New Roman", 25, "bold"),
        bg="silver",
        fg="gold",
        width=20
    )
    btn_login.place(relx=0.5, rely=0.65, anchor="center")

    # 🔥 VERY IMPORTANT — widgets ko background ke upar lao
    title.lift()
    btn_register.lift()
    btn_login.lift()

# ---------------- MAIN WINDOW ----------------
main_window = tk.Tk()
main_window.title("Quiz Application")
main_window.geometry("1000x800")

icon = ImageTk.PhotoImage(Image.open("img.png"))
main_window.iconphoto(False, icon)

load_bg(main_window, "img.png")

enter_btn = tk.Button(main_window,text="ENTER",font=("Arial", 40),command=show_start_screen)
enter_btn.place(relx=0.5, rely=0.8, anchor="center")
enter_btn.lift()

main_window.mainloop()
