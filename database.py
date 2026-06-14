import sqlite3
import bcrypt


def get_connection():
    conn = sqlite3.connect("interview.db", check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        role TEXT NOT NULL,
        interview_type TEXT,
        total_score INTEGER,
        max_score INTEGER,
        feedback TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()


def register_user(username, password):
    """Register a new user with hashed password. Returns True on success, False if username taken."""
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    try:
        conn = get_connection()
        conn.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, hashed)
        )
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False


def login_user(username, password):
    """Verify login. Returns the user row on success, None on failure."""
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()
    conn.close()

    if row and bcrypt.checkpw(password.encode("utf-8"), row["password"]):
        return row
    return None


def save_report(username, role, interview_type, total_score, max_score, feedback):
    conn = get_connection()
    conn.execute(
        """INSERT INTO reports (username, role, interview_type, total_score, max_score, feedback)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (username, role, interview_type, total_score, max_score, feedback)
    )
    conn.commit()
    conn.close()


def get_reports(username):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM reports WHERE username = ? ORDER BY created_at DESC",
        (username,)
    ).fetchall()
    conn.close()
    return rows
