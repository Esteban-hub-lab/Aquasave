from flask import Flask, request, jsonify, render_template
import sqlite3
from datetime import datetime

app = Flask(__name__)
DB_NAME = "watering_system.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            moisture INTEGER NOT NULL,
            pump_status TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()


init_db()


@app.route("/")
def welcome_page():
    return render_template("welcome.html")


@app.route("/dashboard")
def index():
    return render_template("index.html")


@app.route("/members")
def members_page():
    return render_template("members.html")


@app.route("/api/data", methods=["POST"])
def receive_data():
    payload = request.get_json(silent=True) or {}
    moisture = int(payload.get("moisture", 0))
    pump_status = str(payload.get("pump_status", "OFF")).upper()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute(
        "INSERT INTO readings (moisture, pump_status, timestamp) VALUES (?, ?, ?)",
        (moisture, pump_status, now)
    )
    conn.commit()
    conn.close()
    return jsonify({"status": "saved", "timestamp": now}), 200


@app.route("/api/status", methods=["GET"])
def get_status():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    rows = c.execute("SELECT * FROM readings ORDER BY id DESC LIMIT 15").fetchall()
    conn.close()

    history = [dict(r) for r in rows]
    latest = history[0] if history else None
    online = False
    if latest:
        last_dt = datetime.strptime(latest["timestamp"], "%Y-%m-%d %H:%M:%S")
        online = (datetime.now() - last_dt).total_seconds() < 15

    return jsonify({"latest": latest, "online": online, "history": history})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
