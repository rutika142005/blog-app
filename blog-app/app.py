from flask import Flask, render_template, request, redirect, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "secret123"

UPLOAD_FOLDER = "static/uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# DB connection
def get_db():
    return sqlite3.connect("database.db")

conn = sqlite3.connect("database.db")
cur = conn.cursor()

conn = sqlite3.connect("database.db")
cur = conn.cursor()

# ✅ CREATE TABLES FIRST
cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    password TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    content TEXT,
    image TEXT
)
""")
conn.commit()
conn.close()


# Home
@app.route('/')
def home():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM posts")
    posts = cur.fetchall()
    conn.close()
    return render_template("index.html", posts=posts)

# Login
@app.route('/login', methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = request.form["username"]
        p = request.form["password"]

        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=? AND password=?", (u, p))
        user = cur.fetchone()
        conn.close()

        if user:
            session["user"] = u
            return redirect("/")
    return render_template("login.html")

# Write Blog
@app.route('/write', methods=["GET", "POST"])
def write():
    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":
        title = request.form["title"]
        content = request.form["content"]
        file = request.files["image"]

        filename = file.filename
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)

        conn = get_db()
        cur = conn.cursor()
        cur.execute("INSERT INTO posts (title, content, image) VALUES (?, ?, ?)",
                    (title, content, filename))
        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("write.html")

# Edit Blog
@app.route('/edit/<int:id>', methods=["GET", "POST"])
def edit(id):
    conn = get_db()
    cur = conn.cursor()

    if request.method == "POST":
        title = request.form["title"]
        content = request.form["content"]

        cur.execute("UPDATE posts SET title=?, content=? WHERE id=?",
                    (title, content, id))
        conn.commit()
        conn.close()
        return redirect("/")

    cur.execute("SELECT * FROM posts WHERE id=?", (id,))
    post = cur.fetchone()
    conn.close()
    return render_template("edit.html", post=post)

# Delete Blog
@app.route('/delete/<int:id>')
def delete(id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM posts WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/")

# Logout
@app.route('/logout')
def logout():
    session.pop("user", None)
    return redirect("/")

if __name__ == '__main__':
    app.run(debug=True)