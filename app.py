from flask import Flask, request, jsonify, render_template, redirect, url_for, session
import random
from db import get_db, init_db

# =========================
# APP CONFIG
# =========================
app = Flask(__name__)
app.secret_key = "secret_ai"

# init database (buat tabel + user default)
init_db()

# =========================
# DATA
# =========================
MEALS = [
    ("Nasi padang ayam", 750, 18000),
    ("Ayam geprek", 650, 14000),
    ("Ayam rebus + nasi", 650, 14000),
    ("Nasi goreng telur", 600, 12000),
    ("Mie ayam", 620, 12000),
    ("Bakso sapi", 600, 13000),
    ("Bubur ayam", 480, 10000),
    ("Telur rebus + nasi", 550, 9000),
    ("Tempe orek + nasi", 500, 8000),
    ("Indomie + telur", 520, 7000),
]

CHAT_RESPONSES = {
    "protein": [
        "Protein murah: telur, tempe, tahu, ikan kembung 💪"
    ],
    "hemat": [
        "Tips hemat: masak nasi sendiri + lauk warteg 🍚"
    ],
    "fallback": [
        "Aku bisa bantu menu hemat atau protein 😄"
    ]
}

# =========================
# UTILITIES
# =========================
def calc_needs(p):
    bmr = 10*p["weight"] + 6.25*p["height"] - 5*p["age"]
    bmr += 5 if p["gender"] == "male" else -161
    tdee = int(bmr * 1.4)
    return int(bmr), tdee

def premium_required():
    return session.get("user") and session["user"]["is_premium"]

# =========================
# API ROUTES
# =========================
@app.route("/api/chat", methods=["POST"])
def chat():
    msg = request.json.get("msg", "").lower()
    key = "fallback"

    if "protein" in msg:
        key = "protein"
    elif "hemat" in msg:
        key = "hemat"

    reply = random.choice(CHAT_RESPONSES[key])
    return jsonify({"reply": reply})

@app.route("/api/meal-plan", methods=["POST"])
def meal_plan():
    p = request.json
    bmr, tdee = calc_needs(p)

    week = []
    total = 0
    for i in range(7):
        meal = random.choice(MEALS)
        week.append({
            "day": f"Hari {i+1}",
            "items": [{"name": meal[0], "kcal": meal[1], "price": meal[2]}],
            "total_kcal": meal[1],
            "total_price": meal[2]
        })
        total += meal[2]

    return jsonify({
        "needs": {"bmr": bmr, "tdee": tdee},
        "week": week,
        "total_week": total,
        "sisa": p["budget"] - total
    })

@app.route("/api/premium/export")
def export_pdf():
    if not premium_required():
        return jsonify({"error": "Premium only"}), 403

    return jsonify({"message": "Export PDF berhasil (fitur premium)"})

# =========================
# AUTH & PAGES
# =========================
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "SELECT id, username, is_premium FROM users WHERE username=? AND password=?",
            (username, password)
        )
        user = cur.fetchone()
        conn.close()

        if user:
            session["user"] = {
                "id": user[0],
                "username": user[1],
                "is_premium": bool(user[2])
            }
            return redirect(url_for("dashboard"))

    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))

    return render_template("index.html", user=session["user"])

# =========================
# UPGRADE PREMIUM
# =========================
@app.route("/upgrade-premium", methods=["POST"])
def upgrade_premium():
    if "user" not in session:
        return redirect(url_for("login"))

    user_id = session["user"]["id"]

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET is_premium = 1 WHERE id = ?",
        (user_id,)
    )
    conn.commit()
    conn.close()

    # update session supaya langsung berubah
    session["user"]["is_premium"] = True

    return redirect(url_for("dashboard"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# =========================
# RUN APP
# =========================
if __name__ == "__main__":
    app.run(debug=True)
