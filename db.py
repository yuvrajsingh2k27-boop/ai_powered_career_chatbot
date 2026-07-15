import sqlite3
import hashlib

conn = sqlite3.connect("app.db", check_same_thread=False)
c = conn.cursor()

# -------- TABLES --------
c.execute("""
CREATE TABLE IF NOT EXISTS users (
    username TEXT PRIMARY KEY,
    password TEXT
)
""")

c.execute("""
CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    title TEXT
)
""")

c.execute("""
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER,
    role TEXT,
    message TEXT
)
""")

conn.commit()

# -------- PASSWORD --------
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password, hashed):
    return hashlib.sha256(password.encode()).hexdigest() == hashed

# -------- AUTH --------
def signup(username, password):
    c.execute(
        "SELECT * FROM users WHERE username=?",
        (username,)
    )
    if c.fetchone():
        return False
    c.execute(
        "INSERT INTO users VALUES (?, ?)",
        (username, hash_password(password))
    )
    conn.commit()
    return True

def login(username, password):
    c.execute(
        "SELECT password FROM users WHERE username=?",
        (username,)
    )
    result = c.fetchone()
    if result:
        return verify_password(password, result[0])
    return False

# -------- CHAT --------
def create_chat_session(username):
    c.execute(
        "INSERT INTO sessions (username, title) VALUES (?, ?)",
        (username, "New Chat")
    )
    conn.commit()
    return c.lastrowid

def get_sessions(username):
    c.execute(
        "SELECT id, title FROM sessions WHERE username=?",
        (username,)
    )
    return c.fetchall()

def save_message(session_id, role, message):
    c.execute(
        "INSERT INTO messages (session_id, role, message) VALUES (?, ?, ?)",
        (session_id, role, message)
    )
    conn.commit()


def load_messages(session_id):
    c.execute(
        "SELECT role, message FROM messages WHERE session_id=?",
        (session_id,)
    )
    return c.fetchall()