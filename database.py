import sqlite3
import hashlib
from datetime import datetime

DB_NAME = "acad_ai.db"


def get_connection():
    """Creates and returns a connection to the SQLite database."""
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password: str) -> str:
    """Hashes a password using SHA-256 for secure storage."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def init_db():
    """Initializes all required tables in the database."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'student',
            theme TEXT DEFAULT 'Dark Navy Gold',
            language TEXT DEFAULT 'English',
            font_size INTEGER DEFAULT 16,
            subscription TEXT DEFAULT 'Free',
            created_at TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            module TEXT NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS assignment_dataset (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            teacher_username TEXT NOT NULL,
            assignment_title TEXT NOT NULL,
            student_name TEXT,
            criteria TEXT,
            student_text TEXT NOT NULL,
            ai_score REAL,
            ai_detection_status TEXT,
            similarity_notes TEXT,
            feedback TEXT,
            created_at TEXT NOT NULL
        )
    """)

    cursor.execute("SELECT id FROM users WHERE username = 'demo'")
    if not cursor.fetchone():
        cursor.execute("""
            INSERT INTO users (username, email, password_hash, role, theme, language, font_size, subscription, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            "demo",
            "demo@acadai.pro",
            hash_password("demo123"),
            "student",
            "Dark Navy Gold",
            "English",
            16,
            "Demo Trial",
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

    conn.commit()
    conn.close()


def create_user(username: str, email: str, password: str, role: str = "student") -> tuple[bool, str]:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO users (username, email, password_hash, role, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            username.strip().lower(),
            email.strip().lower(),
            hash_password(password),
            role,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))
        conn.commit()
        conn.close()
        return True, "Account created successfully."
    except sqlite3.IntegrityError:
        return False, "Username or email already exists."
    except Exception as e:
        return False, f"Database error: {str(e)}"


def verify_user(username: str, password: str) -> dict | None:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM users WHERE username = ? AND password_hash = ?
    """, (username.strip().lower(), hash_password(password)))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def get_user_settings(username: str) -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT theme, language, font_size, subscription, role FROM users WHERE username = ?
    """, (username.strip().lower(),))
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return {
        "theme": "Dark Navy Gold",
        "language": "English",
        "font_size": 16,
        "subscription": "Free",
        "role": "student"
    }


def update_user_settings(username: str, theme: str, language: str, font_size: int) -> bool:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE users SET theme = ?, language = ?, font_size = ? WHERE username = ?
        """, (theme, language, font_size, username.strip().lower()))
        conn.commit()
        conn.close()
        return True
    except Exception:
        return False


def save_history(username: str, module: str, title: str, content: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO history (username, module, title, content, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (
        username.strip().lower(),
        module,
        title,
        content,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))
    conn.commit()
    conn.close()


def rename_history_item(item_id: int, new_title: str):
    """Renames a saved history entry."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE history SET title = ? WHERE id = ?", (new_title.strip(), item_id))
    conn.commit()
    conn.close()


def delete_history_item(item_id: int):
    """Deletes a saved history entry."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM history WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()


def get_user_history(username: str, limit: int = 50) -> list[dict]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM history WHERE username = ? ORDER BY id DESC LIMIT ?
    """, (username.strip().lower(), limit))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def save_assignment_record(
    teacher_username: str,
    title: str,
    student_name: str,
    criteria: str,
    student_text: str,
    ai_score: float,
    ai_status: str,
    similarity_notes: str,
    feedback: str
):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO assignment_dataset (
            teacher_username, assignment_title, student_name, criteria, student_text,
            ai_score, ai_detection_status, similarity_notes, feedback, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        teacher_username.strip().lower(),
        title,
        student_name,
        criteria,
        student_text,
        ai_score,
        ai_status,
        similarity_notes,
        feedback,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))
    conn.commit()
    conn.close()


def get_assignment_dataset(teacher_username: str) -> list[dict]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM assignment_dataset WHERE teacher_username = ? ORDER BY id DESC
    """, (teacher_username.strip().lower(),))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]