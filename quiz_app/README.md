# QuizPro

QuizPro is a desktop quiz and learning application built with **Python Tkinter** and **MySQL**. Users can create an account, sign in, take subject-based quizzes, read study notes, track their performance, and submit feedback.

All application data is stored in MySQL. The Python application does not contain hard-coded quiz questions or study notes.

## Features

- User registration and sign-in
- Password hashing before storage
- Subject and quiz-type selection
- Multiple-choice, True/False, and Fill-in-the-Blank quizzes
- Automatic scoring and answer explanations
- MySQL-backed quiz attempts and progress history
- Subject-wise accuracy report
- MySQL-backed study notes
- Feedback submission
- Clear separation between UI, authentication, quiz logic, and database access

## Project structure

```text
quiz_app/
├── main_window.py          # Tkinter user interface and navigation
├── user_registration.py    # Registration, validation, login, password hashing
├── Quiz.py                 # Questions, notes, attempts, progress, feedback
├── database.py             # MySQL configuration and connection helpers
├── requirements.txt        # Python dependencies
└── README.md               # Project documentation
```

## Requirements

- Python 3.10 or later
- MySQL Server running locally
- MySQL database user with permission to create/use the database

Install the Python package:

```powershell
py -m pip install -r requirements.txt
```

## MySQL configuration

The default local connection settings are in `database.py`:

| Setting | Default value |
| --- | --- |
| Host | `localhost` |
| Port | `3306` |
| User | `root` |
| Database | `sampleproject` |

Set the MySQL password before starting the application:

```powershell
$env:QUIZPRO_MYSQL_PASSWORD = "Root@123"
```

You may also override the other settings when needed:

```powershell
$env:QUIZPRO_MYSQL_HOST = "localhost"
$env:QUIZPRO_MYSQL_PORT = "3306"
$env:QUIZPRO_MYSQL_USER = "root"
$env:QUIZPRO_MYSQL_DATABASE = "sampleproject"
```

On first launch, the application creates the `sampleproject` database if it does not already exist. Ensure the MySQL service is started first.

## Run the application

```powershell
py main_window.py
```

## MySQL tables

The application uses these tables:

| Table | Purpose |
| --- | --- |
| `users` | Registered user accounts |
| `questions` | Quiz questions, options, answers, and explanations |
| `study_notes` | Subject-wise revision notes |
| `attempts` | Completed quiz scores and dates |
| `feedback` | User feedback messages |

## Adding questions and notes

Add questions and study notes directly using MySQL Workbench, phpMyAdmin, or the MySQL command line. The app reads them from the database each time a quiz or note is opened.

The `Quiz.py` query expects these question columns:

```text
subject, quiz_type, question_text, option1, option2,
correct_answer, explanation, category, level
```

For study notes, use:

```text
subject, overview, section_order, heading, content
```

## Troubleshooting

### “MySQL connection failed”

1. Start MySQL from XAMPP, MySQL Workbench, or Windows Services.
2. Confirm MySQL is using port `3306`.
3. Check the username and password.
4. Set `QUIZPRO_MYSQL_PASSWORD` again in the same PowerShell window before running the app.

### “No questions are available”

The `questions` table has no row matching the selected `subject` and `quiz_type`. Add the required data to MySQL.

### Python command is not found

Install Python, then reopen PowerShell and use `py main_window.py`.

## Architecture

```text
Tkinter UI (main_window.py)
        |
        +--> AuthService (user_registration.py)
        |
        +--> QuizService (Quiz.py)
                    |
                    +--> Database / MySQL (database.py)
```

This structure keeps UI code, business logic, authentication, and database access independent and easier to maintain.
