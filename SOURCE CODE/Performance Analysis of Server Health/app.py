import os
from flask import Flask, render_template, request ,redirect, url_for 
import mysql.connector
import pandas as pd
from sklearn.preprocessing import StandardScaler
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import numpy as np
from sklearn.metrics import classification_report, confusion_matrix
import json
import threading
import time
import random
from collections import deque
from flask import jsonify
import random
from flask import send_from_directory

LIVE_TRAFFIC = deque(maxlen=100)  # last 100 traffic points


GENERATOR_RUNNING = False
ATTACKER_RUNNING = False

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import seaborn as sns


app = Flask(__name__)

BASE_DIR = app.root_path

UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
PREPROCESSED_FOLDER = os.path.join(BASE_DIR, "preprocessed")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PREPROCESSED_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

MODELS_FOLDER = os.path.join(BASE_DIR, "models")
os.makedirs(MODELS_FOLDER, exist_ok=True)

STATS_FILE = os.path.join(MODELS_FOLDER, "training_stats.json")


try:
    SCALER = joblib.load(os.path.join(PREPROCESSED_FOLDER, "scaler.pkl"))
    BINARY_MODEL = joblib.load(os.path.join(MODELS_FOLDER, "binary_ddos_model.pkl"))
    SEVERITY_MODEL = joblib.load(os.path.join(MODELS_FOLDER, "severity_model.pkl"))
except:
    SCALER = BINARY_MODEL = SEVERITY_MODEL = None

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="ddos_system"
    )

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/detector_login", methods=["GET", "POST"])
def detector_login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "detector" and password == "detector":
            return render_template("detector_home.html")
        else:
            return render_template(
                "detector_login.html",
                message="Invalid username or password"
            )

    return render_template("detector_login.html")

@app.route("/detector_home")
def detector_home():
    return render_template("detector_home.html")


@app.route("/upload", methods=["GET", "POST"])
def upload():
    upload_dir = app.config["UPLOAD_FOLDER"]
    existing_files = os.listdir(upload_dir)

    # If a CSV already exists, read and show stats
    if existing_files:
        file_path = os.path.join(upload_dir, existing_files[0])
        df = pd.read_csv(file_path)

        return render_template(
            "upload.html",
            uploaded=True,
            filename=existing_files[0],
            rows=df.shape[0],
            columns=df.shape[1],
            preview=df.head().to_html(classes="table", index=False)
        )

    # Handle new upload
    if request.method == "POST":
        file = request.files.get("file")

        if file and file.filename.endswith(".csv"):
            save_path = os.path.join(upload_dir, file.filename)
            file.save(save_path)

            df = pd.read_csv(save_path)

            return render_template(
                "upload.html",
                uploaded=True,
                filename=file.filename,
                rows=df.shape[0],
                columns=df.shape[1],
                preview=df.head().to_html(classes="table", index=False)
            )

    return render_template("upload.html", uploaded=False)

@app.route("/reupload", methods=["POST"])
def reupload():
    upload_dir = app.config["UPLOAD_FOLDER"]

    for file in os.listdir(upload_dir):
        file_path = os.path.join(upload_dir, file)
        if os.path.isfile(file_path):
            os.remove(file_path)

    return redirect("/upload")

@app.route("/preprocess_page")
def preprocess_page():

    preprocessed_file = os.path.join(PREPROCESSED_FOLDER, "ddos_preprocessed.csv")

    # If already preprocessed → show stats
    if os.path.exists(preprocessed_file):
        df = pd.read_csv(preprocessed_file)
        return render_template(
            "preprocess.html",
            preprocessed=True,
            rows=df.shape[0],
            features=df.shape[1] - 2  # excluding Label & Severity
        )

    # Else → trigger preprocessing
    return redirect(url_for("preprocess"))


@app.route("/preprocess")
def preprocess():

    # 1️⃣ Pick only CSV files
    uploaded_files = [f for f in os.listdir(UPLOAD_FOLDER) if f.endswith(".csv")]

    if not uploaded_files:
        return render_template("preprocess.html", error="No dataset uploaded")

    file_path = os.path.join(UPLOAD_FOLDER, uploaded_files[0])
    df = pd.read_csv(file_path)

    # Step 1: Handle missing values
    df = df.dropna()

    # Step 2: Encode Severity
    severity_map = {
        "Normal": -1,
        "Low": 0,
        "Medium": 1,
        "High": 2
    }
    df["Severity"] = df["Severity"].map(severity_map)

    # Step 3: Separate features and labels
    X = df.drop(["Label", "Severity"], axis=1)
    y_binary = df["Label"]
    y_severity = df["Severity"]

    # Step 4: Feature scaling
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    X_scaled_df = pd.DataFrame(X_scaled, columns=X.columns)

    # 2️⃣ Save scaler for future prediction
    joblib.dump(scaler, os.path.join(PREPROCESSED_FOLDER, "scaler.pkl"))

    # Step 5: Combine back
    final_df = X_scaled_df.copy()
    final_df["Label"] = y_binary.values
    final_df["Severity"] = y_severity.values

    # Step 6: Save preprocessed dataset
    output_path = os.path.join(PREPROCESSED_FOLDER, "ddos_preprocessed.csv")
    final_df.to_csv(output_path, index=False)

    return render_template(
        "preprocess.html",
        preprocessed=True,
        rows=len(final_df),
        features=len(X.columns)
    )

@app.route("/train", methods=["GET", "POST"])
def train_model():

    binary_model_path = os.path.join(MODELS_FOLDER, "binary_ddos_model.pkl")
    severity_model_path = os.path.join(MODELS_FOLDER, "severity_model.pkl")
    preprocessed_file = os.path.join(PREPROCESSED_FOLDER, "ddos_preprocessed.csv")

    # ---------- GET: Show existing model stats ----------
    if request.method == "GET":

        if os.path.exists(binary_model_path) and os.path.exists(severity_model_path) and os.path.exists(STATS_FILE):

            with open(STATS_FILE, "r") as f:
                stats = json.load(f)

            return render_template(
                "train.html",
                trained=True,
                binary_acc=stats["binary_accuracy"],
                severity_acc=stats["severity_accuracy"],
                samples=stats["samples"],
                features=stats["features"],
                binary_metrics=stats["binary_metrics"],
                severity_metrics=stats["severity_metrics"]
            )

        return render_template("train.html", trained=False)


    # ---------- POST: Train Again ----------
    if not os.path.exists(preprocessed_file):
        return render_template("train.html", error="Preprocessed dataset not found")

    df = pd.read_csv(preprocessed_file)

    X = df.drop(["Label", "Severity"], axis=1)
    y_binary = df["Label"]

    # ===== Stage 1: Binary Classification =====
    X_train, X_test, y_train, y_test = train_test_split(
        X, y_binary, test_size=0.2, random_state=42
    )

    binary_model = RandomForestClassifier(n_estimators=100, random_state=42)
    binary_model.fit(X_train, y_train)

    binary_acc = accuracy_score(y_test, binary_model.predict(X_test))

    joblib.dump(binary_model, binary_model_path)

    # ===== Binary metrics =====
    binary_report = classification_report(y_test, binary_model.predict(X_test), output_dict=True)
    binary_cm = confusion_matrix(y_test, binary_model.predict(X_test))

    plt.figure()
    sns.heatmap(binary_cm, annot=True, fmt="d")
    plt.title("Binary Confusion Matrix")
    plt.savefig(os.path.join(MODELS_FOLDER, "binary_cm.png"))
    plt.close()


    # ===== Stage 2: Severity Classification =====
    attack_df = df[df["Label"] == 1]
    # ===== Severity metrics =====
    if attack_df.empty:
        return render_template(
            "train.html",
            trained=True,
            binary_acc=round(binary_acc * 100, 2),
            severity_acc="N/A (No attack samples)",
            samples=len(df),
            features=X.shape[1]
        )
    
    X_sev = attack_df.drop(["Label", "Severity"], axis=1)
    y_sev = attack_df["Severity"]

    Xs_train, Xs_test, ys_train, ys_test = train_test_split(
        X_sev, y_sev, test_size=0.2, random_state=42
    )

    severity_model = RandomForestClassifier(n_estimators=100, random_state=42)
    severity_model.fit(Xs_train, ys_train)

    severity_acc = accuracy_score(ys_test, severity_model.predict(Xs_test))



    severity_report = classification_report(ys_test, severity_model.predict(Xs_test), output_dict=True)
    severity_cm = confusion_matrix(ys_test, severity_model.predict(Xs_test))

    plt.figure()
    sns.heatmap(severity_cm, annot=True, fmt="d")
    plt.title("Severity Confusion Matrix")
    plt.savefig(os.path.join(MODELS_FOLDER, "severity_cm.png"))
    plt.close()


    plt.figure(figsize=(8,5))
    pd.Series(binary_model.feature_importances_, index=X.columns)\
    .sort_values(ascending=False)\
    .head(10)\
    .plot(kind="bar")
    plt.title("Top 10 Feature Importances")
    plt.tight_layout()
    plt.savefig(os.path.join(MODELS_FOLDER, "feature_importance.png"))
    plt.close()

    joblib.dump(severity_model, severity_model_path)

    binary_report = classification_report(
        y_test, binary_model.predict(X_test), output_dict=True
    )

    severity_report = classification_report(
        ys_test, severity_model.predict(Xs_test), output_dict=True
    )

    training_stats = {
        "binary_accuracy": round(binary_acc * 100, 2),
        "severity_accuracy": round(severity_acc * 100, 2),
        "samples": len(df),
        "features": X.shape[1],

        "binary_metrics": {
            "precision": round(binary_report["weighted avg"]["precision"] * 100, 2),
            "recall": round(binary_report["weighted avg"]["recall"] * 100, 2),
            "f1": round(binary_report["weighted avg"]["f1-score"] * 100, 2)
        },

        "severity_metrics": {
            "precision": round(severity_report["weighted avg"]["precision"] * 100, 2),
            "recall": round(severity_report["weighted avg"]["recall"] * 100, 2),
            "f1": round(severity_report["weighted avg"]["f1-score"] * 100, 2)
        }
    }

    with open(STATS_FILE, "w") as f:
        json.dump(training_stats, f)


    return render_template(
        "train.html",
        trained=True,
        binary_acc=round(binary_acc * 100, 2),
        severity_acc=round(severity_acc * 100, 2),
        binary_report=binary_report,
        severity_report=severity_report,
        samples=len(df),
        features=X.shape[1]
    )


@app.route("/models/<filename>")
def model_files(filename):
    return send_from_directory(MODELS_FOLDER, filename)

@app.route("/predict", methods=["GET", "POST"])
def predict():

    result = None
    severity_result = None

    if request.method == "POST":

        # ✅ Load scaler and models from correct folders
        scaler = joblib.load(os.path.join(PREPROCESSED_FOLDER, "scaler.pkl"))
        binary_model = joblib.load(os.path.join(MODELS_FOLDER, "binary_ddos_model.pkl"))
        severity_model = joblib.load(os.path.join(MODELS_FOLDER, "severity_model.pkl"))

        # ✅ Read inputs (ORDER MUST MATCH TRAINING DATA)
        input_features = [
            float(request.form["flow_duration"]),
            float(request.form["total_fwd_packets"]),
            float(request.form["total_bwd_packets"]),
            float(request.form["flow_packets"]),
            float(request.form["flow_bytes"]),
            float(request.form["fwd_pkt_len"]),
            float(request.form["bwd_pkt_len"]),
            float(request.form["pkt_len_std"]),
            float(request.form["syn_flag"]),
            float(request.form["ack_flag"]),
            float(request.form["rst_flag"])
        ]

        # ✅ Scale input
        input_array = np.array(input_features).reshape(1, -1)
        input_scaled = scaler.transform(input_array)

        # ===============================
        # Stage 1: Binary Prediction
        # ===============================
        binary_pred = binary_model.predict(input_scaled)[0]

        if binary_pred == 0:
            result = "Normal Traffic"
        else:
            result = "DDoS Attack Detected"

            # ===============================
            # Stage 2: Severity Prediction
            # ===============================
            severity_pred = SEVERITY_MODEL.predict(input_scaled)[0]

            severity_map = {
                0: "Low",
                1: "Medium",
                2: "High"
            }
            severity_result = severity_map.get(severity_pred, "Unknown")

    return render_template(
        "predict.html",
        result=result,
        severity=severity_result
    )

@app.route("/logout")
def logout():
    return redirect("/")

def get_ip_action(ip):
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT action FROM ip_controls WHERE ip_address=%s", (ip,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row["action"] if row else None


def ml_predict(flow_features, source="unknown"):
    if SCALER is None:
        return {
            "time": time.strftime("%H:%M:%S"),
            "source": source,
            "rate": flow_features[3],
            "status": "MODEL_NOT_READY",
            "severity": "-"
        }

    action = get_ip_action(source)
    if action == "BLOCK":
        record = {
            "time": time.strftime("%H:%M:%S"),
            "source": source,
            "rate": flow_features[3],
            "status": "BLOCKED",
            "severity": "-"
        }

        return record


    rate_limited = False

    if action == "RATE_LIMIT":
        rate_limited = True
        flow_features = flow_features.copy()

        # Reduce packet intensity
        flow_features[3] *= 0.3
        flow_features[4] *= 0.3
        flow_features[1] *= 0.3
        flow_features[2] *= 0.3
        flow_features[8] *= 0.3
        flow_features[9] *= 0.5



    # scaler = joblib.load(os.path.join(PREPROCESSED_FOLDER, "scaler.pkl"))
    # binary_model = joblib.load(os.path.join(MODELS_FOLDER, "binary_ddos_model.pkl"))
    # severity_model = joblib.load(os.path.join(MODELS_FOLDER, "severity_model.pkl"))

    input_array = np.array(flow_features).reshape(1, -1)
    input_scaled = SCALER.transform(input_array)
    binary_pred = BINARY_MODEL.predict(input_scaled)[0]


    timestamp = time.strftime("%H:%M:%S")
    packet_rate = flow_features[3]

    if binary_pred == 0:
        record = {
            "time": timestamp,
            "source": source,
            "rate": packet_rate,
            "status": "Normal",
            "severity": "-"
        }
    else:
        severity_pred = SEVERITY_MODEL.predict(input_scaled)[0]
        severity_map = {0: "Low", 1: "Medium", 2: "High"}
        status_value = "DDoS"

        if rate_limited:
            status_value = "RATE_LIMITED"

        record = {
            "time": timestamp,
            "source": source,
            "rate": packet_rate,
            "status": status_value,
            "severity": severity_map.get(severity_pred, "Unknown")
        }


    # ✅ Store in live traffic
    LIVE_TRAFFIC.append(record)

    # ✅ Store in database
    if record["status"] in ["DDoS", "RATE_LIMITED"]:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO attackers_log (ip_address, status, severity, packet_rate) VALUES (%s,%s,%s,%s)",
            (source, record["status"], record["severity"], record["rate"])
        )
        conn.commit()
        cur.close()
        conn.close()

    return record



def attacker_traffic_loop(flow_features, source_ip, duration):
    start_time = time.time()

    while time.time() - start_time < duration:
        prediction = ml_predict(flow_features, source=source_ip)

        print(f"[ATTACKER] IP={source_ip} →", prediction)

        time.sleep(1)

def synthetic_traffic_generator():
    global GENERATOR_RUNNING

    while GENERATOR_RUNNING:
        flow_features = [
            random.uniform(0.1, 1.5),    # flow duration
            random.randint(5, 30),       # fwd packets
            random.randint(5, 30),       # bwd packets
            random.uniform(40, 80),      # flow packets/s
            random.uniform(1000, 5000),  # flow bytes/s
            random.uniform(40, 60),      # fwd pkt len
            random.uniform(40, 60),      # bwd pkt len
            random.uniform(1, 5),        # pkt len std
            random.randint(5, 20),       # syn
            random.randint(10, 40),      # ack
            random.randint(0, 5)         # rst
        ]

        prediction = ml_predict(flow_features, source="Synthetic User")


        print("Synthetic Traffic →", prediction)

        time.sleep(5)

@app.route("/generator/start")
def start_generator():
    global GENERATOR_RUNNING
    if not GENERATOR_RUNNING:
        GENERATOR_RUNNING = True
        t = threading.Thread(target=synthetic_traffic_generator)
        t.daemon = True
        t.start()
    return "Synthetic Traffic Generator Started"


@app.route("/generator/stop")
def stop_generator():
    global GENERATOR_RUNNING
    GENERATOR_RUNNING = False
    return "Synthetic Traffic Generator Stopped"

@app.route("/generator/status")
def generator_status():
    return jsonify({
        "running": GENERATOR_RUNNING
    })

@app.route("/traffic_generator")
def traffic_generator():
    return render_template("traffic_generator.html")




@app.route("/attacker", methods=["GET", "POST"])
def attacker():
    result = None
    global ATTACKER_RUNNING

    if request.method == "POST":

        source_ip = request.form["source_ip"]
        action = get_ip_action(source_ip)
        if action == "BLOCK":
            return redirect("/ip_blocked")
        attack_mode = request.form["attack_mode"]
        packet_rate = float(request.form["packet_rate"])
        duration = float(request.form["duration"])
        syn_intensity = request.form["syn_intensity"]

        # ===============================
        # DERIVE FEATURES (same as before)
        # ===============================
        flow_duration = 1  # per window (important)
        total_packets = packet_rate * flow_duration

        total_fwd_packets = total_packets * 0.6
        total_bwd_packets = total_packets * 0.4

        flow_packets = packet_rate
        flow_bytes = packet_rate * 600

        fwd_pkt_len = 600
        bwd_pkt_len = 550

        pkt_len_std = 50 if attack_mode == "normal" else 200

        syn_map = {
            "normal": 10,
            "low": 60,
            "medium": 120,
            "high": 220
        }
        syn_flag = syn_map[syn_intensity]

        ack_flag = syn_flag * 0.3
        rst_flag = syn_flag * 0.05

        flow_features = [
            flow_duration,
            total_fwd_packets,
            total_bwd_packets,
            flow_packets,
            flow_bytes,
            fwd_pkt_len,
            bwd_pkt_len,
            pkt_len_std,
            syn_flag,
            ack_flag,
            rst_flag
        ]

        # ===============================
        # START ATTACKER THREAD
        # ===============================
        t = threading.Thread(
            target=attacker_traffic_loop,
            args=(flow_features, source_ip, duration)
        )
        t.daemon = True
        t.start()

        prediction = ml_predict(flow_features, source=source_ip)


        result = {
            "ip": source_ip,
            "attack": prediction["status"],
            "severity": prediction["severity"]
        }

    return render_template("attacker.html", result=result)

@app.route("/ip_blocked")
def ip_blocked():
    return render_template("ip_blocked.html"), 403


@app.route("/live_traffic")
def live_traffic():
    return jsonify(list(LIVE_TRAFFIC))

@app.route("/admin_login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "admin":
            return render_template("admin_home.html")
        else:
            return render_template(
                "admin_login.html",
                message="Invalid username or password"
            )

    return render_template("admin_login.html")


@app.route("/admin_home")
def admin_home():
    return render_template("admin_home.html")

@app.route("/live")
def live():
    return render_template("live.html")

@app.route("/traffic_graph")
def traffic_graph():
    times = [x["time"] for x in LIVE_TRAFFIC]
    rates = [x["rate"] for x in LIVE_TRAFFIC]
    return jsonify({"times": times, "rates": rates})

@app.route("/graph")
def graph():
    return render_template("graph.html")

@app.route("/admin/attackers")
def admin_attackers():
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)

    cur.execute("""
        SELECT 
            a.ip_address,
            a.status,
            a.severity,
            a.packet_rate,
            IFNULL(c.action, 'NONE') AS action
        FROM attackers_log a
        INNER JOIN (
            SELECT ip_address, MAX(timestamp) AS latest
            FROM attackers_log
            GROUP BY ip_address
        ) t
        ON a.ip_address = t.ip_address AND a.timestamp = t.latest
        LEFT JOIN ip_controls c
        ON a.ip_address = c.ip_address
        ORDER BY a.timestamp DESC
    """)

    data = cur.fetchall()
    cur.close()
    conn.close()

    return render_template("admin_attackers.html", data=data)

@app.route("/admin/block/<ip>")
def block_ip(ip):
    conn = get_db_connection()
    cur = conn.cursor()

    # Save control action
    cur.execute(
        "REPLACE INTO ip_controls (ip_address, action) VALUES (%s,'BLOCK')",
        (ip,)
    )

    # ✅ Log block event ONCE
    cur.execute(
        """
        INSERT INTO attackers_log (ip_address, status, severity, packet_rate)
        VALUES (%s, 'BLOCKED', '-', 0)
        """,
        (ip,)
    )

    conn.commit()
    cur.close()
    conn.close()

    return redirect("/admin/attackers")


@app.route("/admin/limit/<ip>")
def rate_limit_ip(ip):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "REPLACE INTO ip_controls (ip_address, action) VALUES (%s,'RATE_LIMIT')",
        (ip,)
    )
    cur.execute(
    """
    INSERT INTO attackers_log (ip_address, status, severity, packet_rate)
    VALUES (%s, 'RATE_LIMITED', '-', 0)
    """,
    (ip,)
    )
    conn.commit()
    cur.close()
    conn.close()
    return redirect("/admin/attackers")

@app.route("/server_health")
def server_health():

    # -------- Traffic-based metrics --------
    if LIVE_TRAFFIC:
        total = len(LIVE_TRAFFIC)
        attack_count = sum(
            1 for x in LIVE_TRAFFIC
            if x["status"] in ["DDoS", "RATE_LIMITED"]
        )

        avg_load = sum(x["rate"] for x in LIVE_TRAFFIC) / total
        attack_ratio = round((attack_count / total) * 100, 2)
    else:
        avg_load = 0
        attack_ratio = 0

    # -------- Control-plane metrics (DB) --------
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM ip_controls WHERE action='BLOCK'")
    blocked_count = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM ip_controls WHERE action='RATE_LIMIT'")
    rate_limited_count = cur.fetchone()[0]

    cur.close()
    conn.close()

    # -------- Health logic --------
    if attack_ratio < 20:
        health = "HEALTHY"
    elif attack_ratio < 50:
        health = "DEGRADED"
    else:
        health = "CRITICAL"

    return jsonify({
        "load": round(avg_load, 2),
        "attack_ratio": attack_ratio,
        "blocked": blocked_count,
        "rate_limited": rate_limited_count,
        "status": health
    })


@app.route("/health")
def health():
    return render_template("server_health.html")


if __name__ == "__main__":
    app.run(debug=True)
