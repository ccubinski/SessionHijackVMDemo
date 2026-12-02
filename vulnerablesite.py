import sqlite3
import secrets
from flask import Flask, request, redirect, url_for, render_template_string, make_response
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
DB_NAME = "users.db"

# In-memory session store: { session_token: { "email": ..., "display_name": ... } }
ACTIVE_SESSIONS = {}

# Toggleable defense for classroom demonstration
SECURITY_CONFIG = {
    "httponly": False  # Start vulnerable so document.cookie can read the token
}


def init_db():
    """Creates the SQLite database and users table if they don't exist."""
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                display_name TEXT NOT NULL,
                password_hash TEXT NOT NULL
            )
        """)


HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>AP Cyber Demo Store</title>
    <style>
        body { font-family: system-ui, sans-serif; max-width: 520px; margin: 40px auto; padding: 0 20px; background: #f4f6f8; color: #222; }
        .card { background: white; padding: 24px; border-radius: 8px; box-shadow: 0 2px 6px rgba(0,0,0,0.08); margin-bottom: 20px; }
        h2 { margin-top: 0; }
        input[type="text"], input[type="email"], input[type="password"] { width: 100%; padding: 10px; margin: 8px 0 16px; border: 1px solid #ccc; border-radius: 4px; box-sizing: border-box; }
        button { background: #0056b3; color: white; border: none; padding: 10px 16px; border-radius: 4px; cursor: pointer; font-size: 14px; }
        button:hover { background: #004494; }
        .btn-danger { background: #c82333; }
        .btn-toggle { background: #333; }
        .banner { padding: 12px; border-radius: 6px; margin-bottom: 20px; font-weight: 600; display: flex; justify-content: space-between; align-items: center; }
        .vuln { background: #ffe3e3; color: #a61e1e; border: 1px solid #ffa8a8; }
        .safe { background: #d3f9d8; color: #2b8a3e; border: 1px solid #8ce99a; }
        .msg { color: #d9480f; font-size: 14px; margin-bottom: 12px; }
        code { background: #eee; padding: 2px 6px; border-radius: 4px; font-size: 13px; }
    </style>
</head>
<body>

    <div class="banner {{ 'safe' if httponly else 'vuln' }}">
        <span>HttpOnly Cookie Flag: {{ 'ENABLED (Protected)' if httponly else 'DISABLED (Vulnerable)' }}</span>
        <form method="POST" action="/toggle-security" style="margin:0;">
            <button type="submit" class="btn-toggle">Toggle Defense</button>
        </form>
    </div>

    {% if message %}
        <div class="card msg">{{ message }}</div>
    {% endif %}

    {% if user %}
        <div class="card">
            <h2>Welcome, {{ user.display_name }}!</h2>
            <p>Signed in as <strong>{{ user.email }}</strong> via session cookie <code>session_id</code>.</p>
            <p><strong>Classroom Check:</strong> Open DevTools Console (<code>F12</code>) and type <code>document.cookie</code> to test if JavaScript can read this session token.</p>
            <form method="POST" action="/logout">
                <button type="submit" class="btn-danger">Log Out</button>
            </form>
        </div>
    {% else %}
        <div class="card">
            <h2>Log In</h2>
            <form method="POST" action="/login">
                <label>Email Address</label>
                <input type="email" name="email" required>
                <label>Password</label>
                <input type="password" name="password" required>
                <button type="submit">Log In</button>
            </form>
        </div>

        <div class="card">
            <h2>Create New Account</h2>
            <form method="POST" action="/register">
                <label>Display Name</label>
                <input type="text" name="display_name" placeholder="e.g., Alex Rivera" required>
                <label>Email Address</label>
                <input type="email" name="email" placeholder="alex@example.com" required>
                <label>Choose Password</label>
                <input type="password" name="password" required>
                <button type="submit">Register & Save Account</button>
            </form>
        </div>
    {% endif %}

</body>
</html>
"""


def get_current_user():
    token = request.cookies.get("session_id")
    return ACTIVE_SESSIONS.get(token)


@app.route("/")
def index():
    msg = request.args.get("msg", "")
    return render_template_string(
        HTML_TEMPLATE,
        user=get_current_user(),
        httponly=SECURITY_CONFIG["httponly"],
        message=msg
    )


@app.route("/register", methods=["POST"])
def register():
    display_name = request.form.get("display_name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    if not display_name or not email or not password:
        return redirect(url_for("index", msg="Display name, email, and password are required."))

    pw_hash = generate_password_hash(password)

    try:
        with sqlite3.connect(DB_NAME) as conn:
            conn.execute(
                "INSERT INTO users (email, display_name, password_hash) VALUES (?, ?, ?)",
                (email, display_name, pw_hash)
            )
        return redirect(url_for("index", msg=f"Account created for {display_name} ({email})! You can now log in."))
    except sqlite3.IntegrityError:
        return redirect(url_for("index", msg="An account with that email already exists."))


@app.route("/login", methods=["POST"])
def login():
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    with sqlite3.connect(DB_NAME) as conn:
        row = conn.execute(
            "SELECT display_name, password_hash FROM users WHERE email = ?",
            (email,)
        ).fetchone()

    if row and check_password_hash(row[1], password):
        token = secrets.token_hex(16)
        ACTIVE_SESSIONS[token] = {
            "email": email,
            "display_name": row[0]
        }

        resp = make_response(redirect(url_for("index")))
        resp.set_cookie(
            "session_id",
            token,
            httponly=SECURITY_CONFIG["httponly"],
            samesite="Lax"
        )
        return resp

    return redirect(url_for("index", msg="Invalid email or password."))


@app.route("/logout", methods=["POST"])
def logout():
    token = request.cookies.get("session_id")
    ACTIVE_SESSIONS.pop(token, None)
    resp = make_response(redirect(url_for("index", msg="Logged out.")))
    resp.delete_cookie("session_id")
    return resp


@app.route("/toggle-security", methods=["POST"])
def toggle_security():
    SECURITY_CONFIG["httponly"] = not SECURITY_CONFIG["httponly"]
    return redirect(url_for("index", msg="Security setting updated. Log out and back in to issue a new cookie with the updated flag."))


if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5000, debug=False)
