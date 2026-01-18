from flask import Flask, render_template, request, jsonify, redirect, session
import sqlite3
import pickle
import numpy as np
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "metaburn_ai_secret_key"

# -------------------------------
# LOAD ML MODEL
# -------------------------------
model = pickle.load(open("model.pkl", "rb"))

DB_NAME = "metaburn.db"

# -------------------------------
# DATABASE CONNECTION (SAFE)
# -------------------------------
def get_db():
    con = sqlite3.connect(DB_NAME, timeout=10, check_same_thread=False)
    con.row_factory = sqlite3.Row
    return con

# -------------------------------
# INIT DATABASE
# -------------------------------
def init_db():
    with get_db() as con:
        con.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
        """)

        con.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            gender TEXT,
            age INTEGER,
            height REAL,
            weight REAL,
            duration REAL,
            heart_rate REAL,
            body_temp REAL,
            calories REAL,
            time TEXT
        )
        """)

        con.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            message TEXT,
            time TEXT
        )
        """)

init_db()

# -------------------------------
# ROUTES
# -------------------------------
@app.route("/")
def home():
    return render_template("index.html")

# -------------------------------
# REGISTER
# -------------------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")

        if not name or not email or not password:
            return "All fields required", 400

        hashed = generate_password_hash(password)

        try:
            with get_db() as con:
                con.execute(
                    "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                    (name, email, hashed)
                )
            return redirect("/login")
        except sqlite3.IntegrityError:
            return "Email already registered"

    return render_template("register.html")

# -------------------------------
# LOGIN
# -------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        if not email or not password:
            return "Invalid input", 400

        with get_db() as con:
            user = con.execute(
                "SELECT * FROM users WHERE email=?", (email,)
            ).fetchone()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            return redirect("/predict")

        return "Invalid credentials"

    return render_template("login.html")

# -------------------------------
# LOGOUT (ONLY ONCE ✅)
# -------------------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# -------------------------------
# PROTECTED PAGES
# -------------------------------
@app.route("/predict")
def predict_page():
    if "user_id" not in session:
        return redirect("/login")
    return render_template("predict.html", name=session["name"])

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")
    return render_template("dashboard.html")

@app.route("/contact")
def contact():
    if "user_id" not in session:
        return redirect("/login")
    return render_template("contact.html")

# -------------------------------
# PREDICTION API
# -------------------------------
@app.route("/predict-calories", methods=["POST"])
def predict_calories():
    if "user_id" not in session:
        return jsonify({"error": "Login required"}), 401

    data = request.json

    try:
        gender = 0 if data["gender"].lower() == "male" else 1

        features = np.array([[
            gender,
            int(data["age"]),
            float(data["height"]),
            float(data["weight"]),
            float(data["duration"]),
            float(data["heart_rate"]),
            float(data["body_temp"])
        ]])

        calories = round(float(model.predict(features)[0]), 2)

        with get_db() as con:
            con.execute("""
                INSERT INTO predictions
                (user_id, gender, age, height, weight, duration,
                 heart_rate, body_temp, calories, time)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                session["user_id"],
                data["gender"],
                int(data["age"]),
                float(data["height"]),
                float(data["weight"]),
                float(data["duration"]),
                float(data["heart_rate"]),
                float(data["body_temp"]),
                calories,
                datetime.now().strftime("%d %b %Y | %I:%M %p")
            ))

        return jsonify({"calories": calories})

    except Exception as e:
        return jsonify({"error": "Invalid input"}), 400

# -------------------------------
# HISTORY API
# -------------------------------
@app.route("/history")
def history():
    if "user_id" not in session:
        return jsonify([])

    with get_db() as con:
        rows = con.execute("""
            SELECT gender, age, height, weight, duration,
                   heart_rate, body_temp, calories, time
            FROM predictions
            WHERE user_id=?
            ORDER BY id DESC
        """, (session["user_id"],)).fetchall()

    return jsonify([dict(r) for r in rows])

# -------------------------------
# FEEDBACK API
# -------------------------------
@app.route("/feedback", methods=["POST"])
def feedback():
    if "user_id" not in session:
        return jsonify({"error": "Login required"}), 401

    msg = request.json.get("message")
    if not msg:
        return jsonify({"error": "Message required"}), 400

    with get_db() as con:
        con.execute("""
            INSERT INTO feedback (user_id, message, time)
            VALUES (?, ?, ?)
        """, (
            session["user_id"],
            msg,
            datetime.now().strftime("%d %b %Y | %I:%M %p")
        ))

    return jsonify({"status": "saved"})

@app.route("/about")
def about():
    return render_template("about.html")

# -------------------------------
# RUN APP
# -------------------------------
if __name__ == "__main__":
    app.run(debug=False, threaded=True)
