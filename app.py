from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
import qrcode
import io
import base64
from datetime import datetime
import os
from urllib.parse import quote

app = Flask(__name__)

# Production-ready configuration via environment variables
app.secret_key = os.environ.get("SECRET_KEY", "change-this-long-random-secret-in-production")
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")
BASE_URL = os.environ.get("BASE_URL", "https://portal.iponigeria.net").rstrip("/")

# Database path — on Render with persistent disk, mount it here
DB_PATH = os.environ.get("DB_PATH", "documents.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_number TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            verification_date TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def generate_qr_base64(url):
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode()

@app.route("/qr/")
def verify():
    file_id = request.args.get("fileId")
    if not file_id:
        return render_template("not_found.html"), 404

    conn = get_db()
    doc = conn.execute(
        "SELECT * FROM documents WHERE file_number = ?", (file_id,)
    ).fetchone()
    conn.close()

    if not doc:
        return render_template("not_found.html"), 404

    # Current date/time in the format matching the screenshots
    now = datetime.now()
    verification_date = now.strftime("%a, %d %b %Y, %H:%M")

    return render_template(
        "verify.html",
        file_number=doc["file_number"],
        title=doc["title"],
        verification_date=verification_date,
    )

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["logged_in"] = True
            return redirect(url_for("admin"))
        return render_template("login.html", error="Invalid username or password")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if not session.get("logged_in"):
        return redirect(url_for("login"))

    generated = None
    if request.method == "POST":
        file_number = request.form.get("file_number", "").strip()
        title = request.form.get("title", "").strip()

        if file_number and title:
            now = datetime.utcnow().isoformat() + "Z"
            conn = get_db()
            try:
                conn.execute(
                    """INSERT INTO documents 
                       (file_number, title, verification_date, created_at) 
                       VALUES (?, ?, ?, ?)""",
                    (file_number, title, "", now),
                )
                conn.commit()
            except sqlite3.IntegrityError:
                conn.execute(
                    """UPDATE documents 
                       SET title = ?, created_at = ? 
                       WHERE file_number = ?""",
                    (title, now, file_number),
                )
                conn.commit()
            conn.close()

            # Properly encode the file number for the URL
            encoded_file = quote(file_number, safe="")
            url = f"{BASE_URL}/qr/?fileId={encoded_file}"
            qr_b64 = generate_qr_base64(url)

            generated = {
                "file_number": file_number,
                "title": title,
                "url": url,
                "qr_base64": qr_b64,
            }

    conn = get_db()
    search = request.args.get("q", "").strip()
    
    if search:
        documents = conn.execute(
            "SELECT * FROM documents WHERE file_number LIKE ? ORDER BY created_at DESC LIMIT 100",
            (f"%{search}%",)
        ).fetchall()
    else:
        documents = conn.execute(
            "SELECT * FROM documents ORDER BY created_at DESC LIMIT 100"
        ).fetchall()
    
    total = conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
    conn.close()

    return render_template(
        "admin.html",
        generated=generated,
        documents=documents,
        total=total,
        search=search,
    )

@app.route("/")
def index():
    return redirect(url_for("login"))

# Initialize database on startup
init_db()

if __name__ == "__main__":
    # Local development only
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
