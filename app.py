import random
import datetime
import sqlite3
import numpy as np
from flask import Flask, jsonify, request
from flask_cors import CORS
import joblib
import smtplib
from email.message import EmailMessage
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import os

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

DB = "users.db"

# ================= EMAIL CONFIG =================
SERVICE_EMAIL = "autoforenxservice@gmail.com"
EMAIL_PASSWORD = "iszkmimunbwlpsuh"

# ================= LOAD ML MODEL =================
fuel_spam_model = joblib.load("my_trained_model.pkl")

# ================= DATABASE =================
def get_db():
    return sqlite3.connect(DB, check_same_thread=False)

def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        phone TEXT UNIQUE,
        password TEXT,
        email TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS otp_sessions (
        phone TEXT PRIMARY KEY,
        otp TEXT,
        created_at TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS vehicle_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fuel REAL,
        speed INTEGER,
        temperature INTEGER,
        distance REAL,
        smoke TEXT,
        fuel_spam TEXT,
        confidence INTEGER,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ================= LOGIN =================
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    identifier = data.get("identifier")
    password = data.get("password")

    conn = get_db()
    c = conn.cursor()
    c.execute("""
        SELECT username FROM users
        WHERE (username=? OR phone=?) AND password=?
    """, (identifier, identifier, password))
    user = c.fetchone()
    conn.close()

    if user:
        return jsonify({"message": "success", "username": user[0]})
    return jsonify({"message": "invalid"}), 401

# ================= REGISTER + OTP =================
@app.route("/send-otp", methods=["POST"])
def send_otp():
    data = request.json
    otp = str(random.randint(100000, 999999))
    created_at = datetime.datetime.now().isoformat()

    conn = get_db()
    c = conn.cursor()

    c.execute("""
        INSERT OR REPLACE INTO otp_sessions(phone, otp, created_at)
        VALUES (?, ?, ?)
    """, (data["phone"], otp, created_at))

    c.execute("""
        INSERT OR IGNORE INTO users(username, phone, password, email)
        VALUES (?, ?, ?, ?)
    """, (
        data["name"],
        data["phone"],
        data["password"],
        data.get("email", "")
    ))

    conn.commit()
    conn.close()

    print(f"""
    ====================================
    📱 AutoForenX – OTP Verification

    Your One-Time Password (OTP) is:
    🔐 {otp}

    This OTP is valid for 60 seconds.
    Please do not share this OTP with anyone.

    – Team AutoForenX 🚗
    ====================================
    """)
    return jsonify({"message": "otp_sent"})

@app.route("/verify-otp", methods=["POST"])
def verify_otp():
    data = request.json
    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT otp, created_at FROM otp_sessions WHERE phone=?",
              (data["phone"],))
    row = c.fetchone()

    if not row:
        return jsonify({"message": "invalid"}), 401

    saved_otp, created_at = row
    created_at = datetime.datetime.fromisoformat(created_at)

    if (datetime.datetime.now() - created_at).seconds > 60:
        return jsonify({"message": "expired"}), 401

    if data["otp"] == saved_otp:
        c.execute("DELETE FROM otp_sessions WHERE phone=?", (data["phone"],))
        conn.commit()
        conn.close()
        return jsonify({"message": "verified"})

    conn.close()
    return jsonify({"message": "invalid"}), 401

# ================= VEHICLE STATE =================
vehicle = {
    "fuel": 75.0,
    "speed": 60,
    "temperature": 85,
    "distance": 120.0,
    "smoke": "Low"
}

# ================= SMOKE HISTORY (GLOBAL) =================
smoke_history = []

smoke_alert_triggered = False
total_high_smoke_events = 0

prev = {
    "fuel": vehicle["fuel"],
    "distance": vehicle["distance"],
    "time": datetime.datetime.now()
}

# ================= LAST ML DETECTION (GLOBAL) =================
last_detection = {
    "fuel_spam": "Normal",
    "confidence": 0,
    "risk": "Low"
}

# ================= FRAUD EVENT MEMORY =================
fraud_event_active = False
fraud_event_confidence = 0
fraud_event_risk = "Low"

# ================= LIVE DATA =================
@app.route("/live-data")
def live_data():
    global prev, last_detection

    now = datetime.datetime.now()
    time_gap = max((now - prev["time"]).seconds, 1)

    fraud_triggered = request.args.get("fraud") == "1"

    fuel_drop = random.uniform(0.1, 0.5)

    if fraud_triggered:
        fuel_drop = random.uniform(4.0, 7.0)

    vehicle["fuel"] = max(vehicle["fuel"] - fuel_drop, 0)
    vehicle["speed"] = random.randint(40, 90)
    vehicle["temperature"] = random.randint(85, 105)
    vehicle["distance"] += random.uniform(0.5, 2)

    current_smoke = "High" if vehicle["temperature"] > 95 else "Low"
    smoke_history.append(current_smoke)
    if len(smoke_history) > 5:
        smoke_history.pop(0)

    global smoke_alert_triggered, total_high_smoke_events

    if smoke_history.count("High") >= 3:
        vehicle["smoke"] = "High"

        if not smoke_alert_triggered:
            smoke_alert_triggered = True
            total_high_smoke_events += 1
    else:
        vehicle["smoke"] = "Low"

    fuel_status = "Empty" if vehicle["fuel"] == 0 else \
                  "Low" if vehicle["fuel"] < 15 else "Normal"

    fuel_change = prev["fuel"] - vehicle["fuel"]
    distance_change = vehicle["distance"] - prev["distance"]

    features = np.array([[vehicle["fuel"], fuel_change, vehicle["distance"],
                          vehicle["speed"], vehicle["temperature"],
                          time_gap, distance_change * 0.08,
                          fuel_change,
                          0 if fuel_change == 0 else distance_change / fuel_change,
                          1 if fuel_change > 2 else 0,
                          random.randint(1500, 3000)]])

    fuel_spam, confidence, risk = "Normal", 0, "Low"

    try:
        proba = fuel_spam_model.predict_proba(features)[0]
        confidence = int(proba[1] * 100)

        if confidence >= 85:
            fuel_spam, risk = "Detected", "High"
        elif confidence >= 60:
            fuel_spam, risk = "Suspected", "Medium"
    except:
        pass

    # 🔥 FORCE CLEAR DETECTION FOR DEMO
    global fraud_event_active, fraud_event_confidence, fraud_event_risk

    if fraud_triggered:
        fuel_spam = "Detected"
        confidence = random.randint(90, 98)
        risk = "High"

        # store fraud event for service history
        fraud_event_active = True
        fraud_event_confidence = confidence
        fraud_event_risk = risk
        
    # 🔥 STORE LAST DETECTION
    last_detection["fuel_spam"] = fuel_spam
    last_detection["confidence"] = confidence
    last_detection["risk"] = risk

    alerts = []
    if fuel_status != "Normal":
        alerts.append(f"Fuel {fuel_status}")
    if vehicle["smoke"] == "High":
        alerts.append("Sustained high smoke emission detected")
    if fuel_spam != "Normal":
        alerts.append(f"{fuel_spam} fuel anomaly detected")

    conn = get_db()
    c = conn.cursor()
    c.execute("""
        INSERT INTO vehicle_logs
        (fuel, speed, temperature, distance, smoke, fuel_spam, confidence)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (vehicle["fuel"], vehicle["speed"], vehicle["temperature"],
          vehicle["distance"], vehicle["smoke"], fuel_spam, confidence))
    conn.commit()
    conn.close()

    prev = {"fuel": vehicle["fuel"], "distance": vehicle["distance"], "time": now}

    return jsonify({
        "fuel": round(vehicle["fuel"], 2),
        "speed": vehicle["speed"],
        "temperature": vehicle["temperature"],
        "distance": round(vehicle["distance"], 2),
        "smoke": vehicle["smoke"],
        "fuel_status": fuel_status,
        "fuel_spam": fuel_spam,
        "fuel_spam_confidence": confidence,
        "fuel_spam_risk": risk,
        "alerts": alerts
    })

# ================= SERVICE PDF =================
def generate_service_pdf(data):
    filename = "AutoForenX_Service_Report.pdf"
    c = canvas.Canvas(filename, pagesize=A4)

    y = 800

    c.setFont("Helvetica-Bold", 18)
    c.drawString(40, y, "AutoForenX Vehicle Forensic Report")

    y -= 40
    c.setFont("Helvetica", 12)

    c.drawString(40, y, f"Fuel Level: {data['fuel']} %")
    y -= 20
    c.drawString(40, y, f"Fuel Status: {data['fuel_status']}")

    y -= 20
    c.drawString(40, y, f"Speed: {data['speed']} km/h")

    y -= 20
    c.drawString(40, y, f"Temperature: {data['temperature']} °C")

    y -= 20
    c.drawString(40, y, f"Smoke Emission: {data['smoke']}")

    y -= 40
    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, y, "Fuel Behavior Analysis")

    y -= 25
    c.setFont("Helvetica", 12)

    c.drawString(40, y, f"Fuel Fraud Status: {data['fuel_spam']}")

    y -= 20
    c.drawString(40, y, f"ML Confidence: {data['fuel_spam_confidence']} %")

    y -= 20
    c.drawString(40, y, f"Risk Level: {data['fuel_spam_risk']}")

    y -= 40
    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, y, "System Alerts")

    y -= 25
    c.setFont("Helvetica", 12)

    if len(data["alerts"]) == 0:
        c.drawString(40, y, "No anomalies detected")
    else:
        for alert in data["alerts"]:
            c.drawString(40, y, "- " + alert)
            y -= 20

    c.showPage()
    c.save()

    return filename

# ================= SERVICE EMAIL =================
@app.route("/request-service", methods=["POST"])
def request_service():
    global last_detection

    fuel_status = (
        "Empty" if vehicle["fuel"] == 0 else
        "Low" if vehicle["fuel"] < 15 else "Normal"
    )

    alerts = []

    # Fuel Low Alert
    if fuel_status != "Normal":
        alerts.append(f"Fuel level {fuel_status}")

    # Smoke history alert
    if smoke_alert_triggered:
        alerts.append(
            f"Sustained high smoke emission detected "
            f"({total_high_smoke_events} event(s) recorded)"
        )

    # Fuel fraud history alert
    if fraud_event_active:
        alerts.append(
            f"Fuel fraud detected ({fraud_event_confidence}% confidence, Risk: {fraud_event_risk})"
        )

    service_data = {
        "fuel": round(vehicle["fuel"], 2),
        "fuel_status": fuel_status,
        "speed": vehicle["speed"],
        "temperature": vehicle["temperature"],
        "distance": round(vehicle["distance"], 2),
        "smoke": vehicle["smoke"],
        "fuel_spam": "Detected" if fraud_event_active else "Normal",
        "fuel_spam_confidence": fraud_event_confidence,
        "fuel_spam_risk": fraud_event_risk,
        "alerts": alerts
    }

    pdf_file = generate_service_pdf(service_data)

    msg = EmailMessage()
    msg["Subject"] = "AutoForenX – Vehicle Service Request"
    msg["From"] = SERVICE_EMAIL
    msg["To"] = SERVICE_EMAIL
    msg.set_content(
        "AutoForenX has detected vehicle anomalies.\n"
        "Please see attached forensic report."
    )

    with open(pdf_file, "rb") as f:
        msg.add_attachment(
            f.read(),
            maintype="application",
            subtype="pdf",
            filename=pdf_file
        )

    try:
        print("PDF File:", pdf_file)
        print("Email From:", SERVICE_EMAIL)

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(SERVICE_EMAIL, EMAIL_PASSWORD)
            print("Login Success")

            server.send_message(msg)
            print("Email Sent Successfully")

        if os.path.exists(pdf_file):
            os.remove(pdf_file)

        return jsonify({
            "message": "service_request_sent",
            "status": "success"
        })

    except Exception as e:
        print("EMAIL ERROR:", str(e))

        return jsonify({
            "message": "failed",
            "error": str(e)
        }), 500

# ================= HISTORY =================
@app.route("/history")
def history():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT fuel, temperature, timestamp FROM vehicle_logs ORDER BY id DESC LIMIT 15")
    rows = c.fetchall()
    conn.close()
    return jsonify(rows[::-1])

if __name__ == "__main__":
    app.run(debug=True)