import os
import sqlite3
import threading
import time
from datetime import datetime
from urllib.parse import urlparse

import ping3
import requests
import schedule
from flask import Flask, jsonify, redirect, render_template, request, url_for

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), "server_monitor.db")
DEFAULT_SERVERS = [
    ("Google", "https://www.google.com"),
    ("Microsoft", "https://www.microsoft.com"),
    ("Aithent", "https://www.aithent.com"),
]


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def ensure_schema(conn):
    columns = [row[1] for row in conn.execute("PRAGMA table_info(servers)").fetchall()]
    if "checks_total" not in columns:
        conn.execute("ALTER TABLE servers ADD COLUMN checks_total INTEGER DEFAULT 0")
    if "uptime_checks" not in columns:
        conn.execute("ALTER TABLE servers ADD COLUMN uptime_checks INTEGER DEFAULT 0")
    if "last_status" not in columns:
        conn.execute("ALTER TABLE servers ADD COLUMN last_status TEXT")
    if "flip_flop_count" not in columns:
        conn.execute("ALTER TABLE servers ADD COLUMN flip_flop_count INTEGER DEFAULT 0")
    if "latency_ms" not in columns:
        conn.execute("ALTER TABLE servers ADD COLUMN latency_ms REAL DEFAULT NULL")
    if "last_error" not in columns:
        conn.execute("ALTER TABLE servers ADD COLUMN last_error TEXT")


def init_db():
    with get_db() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS servers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                url TEXT NOT NULL,
                current_status TEXT NOT NULL DEFAULT 'offline',
                last_checked TEXT
            );

            CREATE TABLE IF NOT EXISTS incidents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                server_id INTEGER NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT,
                duration TEXT,
                status TEXT NOT NULL DEFAULT 'open'
            );

            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                server_id INTEGER NOT NULL,
                alert_type TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                message TEXT NOT NULL
            );
            """
        )
        ensure_schema(conn)

        server_count = conn.execute("SELECT COUNT(*) AS count FROM servers").fetchone()["count"]
        if server_count == 0:
            for name, url in DEFAULT_SERVERS:
                conn.execute(
                    """
                    INSERT INTO servers (name, url, current_status, last_checked, checks_total, uptime_checks, last_status, flip_flop_count, latency_ms, last_error)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (name, url, "offline", None, 0, 0, "offline", 0, None, None),
                )


def calculate_availability(server):
    if server.get("checks_total", 0) == 0:
        return 100.0 if server.get("current_status") == "online" else 0.0
    return round((server.get("uptime_checks", 0) / server.get("checks_total", 1)) * 100, 1)


def determine_status(ping_ok, http_ok):
    return "online" if (ping_ok or http_ok) else "offline"


def record_status_change(conn, server, new_status, now):
    previous_status = server.get("last_status") or server.get("current_status")

    if new_status == "online":
        conn.execute(
            "UPDATE servers SET current_status = ?, last_checked = ?, checks_total = checks_total + 1, uptime_checks = uptime_checks + 1, last_status = ?, latency_ms = ?, last_error = ? WHERE id = ?",
            (new_status, now, new_status, server.get("latency_ms"), server.get("last_error"), server["id"]),
        )
    else:
        conn.execute(
            "UPDATE servers SET current_status = ?, last_checked = ?, checks_total = checks_total + 1, last_status = ?, latency_ms = ?, last_error = ? WHERE id = ?",
            (new_status, now, new_status, server.get("latency_ms"), server.get("last_error"), server["id"]),
        )

    if previous_status and previous_status != new_status:
        conn.execute(
            "UPDATE servers SET flip_flop_count = flip_flop_count + 1 WHERE id = ?",
            (server["id"],),
        )
        flip_flop = conn.execute(
            "SELECT flip_flop_count FROM servers WHERE id = ?",
            (server["id"],),
        ).fetchone()
        if flip_flop and flip_flop["flip_flop_count"] >= 2:
            conn.execute(
                "INSERT INTO alerts (server_id, alert_type, timestamp, message) VALUES (?, ?, ?, ?)",
                (server["id"], "flip-flop", now, f"{server['name']} changed state repeatedly"),
            )

    if previous_status != new_status:
        if previous_status == "online" and new_status == "offline":
            conn.execute(
                "INSERT INTO incidents (server_id, start_time, end_time, duration, status) VALUES (?, ?, ?, ?, ?)",
                (server["id"], now, None, None, "open"),
            )
            conn.execute(
                "INSERT INTO alerts (server_id, alert_type, timestamp, message) VALUES (?, ?, ?, ?)",
                (server["id"], "downtime", now, f"{server['name']} went offline"),
            )
        elif previous_status == "offline" and new_status == "online":
            open_incident = conn.execute(
                "SELECT id, start_time FROM incidents WHERE server_id = ? AND status = 'open' ORDER BY id DESC LIMIT 1",
                (server["id"],),
            ).fetchone()
            if open_incident:
                start_time = datetime.fromisoformat(open_incident["start_time"])
                end_time = datetime.fromisoformat(now)
                duration = str(end_time - start_time)
                conn.execute(
                    "UPDATE incidents SET end_time = ?, duration = ?, status = 'resolved' WHERE id = ?",
                    (now, duration, open_incident["id"]),
                )
            conn.execute(
                "INSERT INTO alerts (server_id, alert_type, timestamp, message) VALUES (?, ?, ?, ?)",
                (server["id"], "recovery", now, f"{server['name']} is back online"),
            )


@app.route("/")
def index():
    with get_db() as conn:
        servers = conn.execute(
            "SELECT * FROM servers ORDER BY id"
        ).fetchall()
        incidents = conn.execute(
            """
            SELECT incidents.id, incidents.server_id, incidents.start_time, incidents.end_time,
                   incidents.duration, incidents.status, servers.name AS server_name
            FROM incidents
            LEFT JOIN servers ON incidents.server_id = servers.id
            ORDER BY incidents.id DESC LIMIT 10
            """
        ).fetchall()
        alerts = conn.execute(
            "SELECT * FROM alerts ORDER BY id DESC LIMIT 10"
        ).fetchall()

    server_rows = []
    for row in servers:
        server = dict(row)
        server["availability_percentage"] = calculate_availability(server)
        server_rows.append(server)

    incident_rows = [dict(row) for row in incidents]
    alert_rows = [dict(row) for row in alerts]

    online_count = sum(1 for server in server_rows if server["current_status"] == "online")
    offline_count = len(server_rows) - online_count

    alert_summary = {}
    for alert in alert_rows:
        alert_summary[alert["alert_type"]] = alert_summary.get(alert["alert_type"], 0) + 1

    return render_template(
        "index.html",
        servers=server_rows,
        incidents=incident_rows,
        alerts=alert_rows,
        online_count=online_count,
        offline_count=offline_count,
        alert_summary=alert_summary,
    )


@app.route("/add_server", methods=["POST"])
def add_server():
    name = request.form.get("name", "").strip()
    url = request.form.get("url", "").strip()
    if not name or not url:
        return redirect(url_for("index"))

    with get_db() as conn:
        conn.execute(
            "INSERT INTO servers (name, url, current_status, last_checked, checks_total, uptime_checks, last_status, flip_flop_count, latency_ms, last_error) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (name, url, "offline", None, 0, 0, "offline", 0, None, None),
        )

    return redirect(url_for("index"))


@app.route("/api/servers")
def api_servers():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM servers ORDER BY id").fetchall()
    server_rows = []
    for row in rows:
        server = dict(row)
        server["availability_percentage"] = calculate_availability(server)
        server_rows.append(server)
    return jsonify(server_rows)


@app.route("/api/alerts")
def api_alerts():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM alerts ORDER BY id DESC LIMIT 20").fetchall()
    return jsonify([dict(row) for row in rows])


@app.route("/api/refresh", methods=["POST"])
def api_refresh():
    check_all_servers()
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM servers ORDER BY id").fetchall()

    server_rows = []
    for row in rows:
        server = dict(row)
        server["availability_percentage"] = calculate_availability(server)
        server_rows.append(server)

    online_count = sum(1 for server in server_rows if server["current_status"] == "online")
    offline_count = len(server_rows) - online_count

    with get_db() as conn:
        alerts = conn.execute("SELECT * FROM alerts ORDER BY id DESC LIMIT 20").fetchall()

    alert_rows = [dict(alert) for alert in alerts]
    alert_summary = {}
    for alert in alert_rows:
        alert_summary[alert["alert_type"]] = alert_summary.get(alert["alert_type"], 0) + 1

    return jsonify({
        "status": "ok",
        "online_count": online_count,
        "offline_count": offline_count,
        "servers": server_rows,
        "alert_summary": alert_summary,
    })


@app.route("/simulate_failure", methods=["POST"])
def simulate_failure():
    payload = request.get_json(silent=True) or {}
    server_id = payload.get("server_id")

    with get_db() as conn:
        if server_id:
            server = conn.execute("SELECT * FROM servers WHERE id = ?", (server_id,)).fetchone()
        else:
            server = conn.execute("SELECT * FROM servers ORDER BY id LIMIT 1").fetchone()

        if not server:
            return jsonify({"status": "error", "message": "No server available"})

        now = datetime.now().isoformat(timespec="seconds")
        record_status_change(conn, dict(server), "offline", now)

    return jsonify({"status": "ok", "message": f"{server['name']} marked offline for demo"})


@app.route("/simulate_recovery", methods=["POST"])
def simulate_recovery():
    payload = request.get_json(silent=True) or {}
    server_id = payload.get("server_id")

    with get_db() as conn:
        if server_id:
            server = conn.execute("SELECT * FROM servers WHERE id = ?", (server_id,)).fetchone()
        else:
            server = conn.execute("SELECT * FROM servers ORDER BY id LIMIT 1").fetchone()

        if not server:
            return jsonify({"status": "error", "message": "No server available"})

        now = datetime.now().isoformat(timespec="seconds")
        record_status_change(conn, dict(server), "online", now)

    return jsonify({"status": "ok", "message": f"{server['name']} marked online for demo"})


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


def check_server(server):
    now = datetime.now().isoformat(timespec="seconds")
    host = urlparse(server["url"]).hostname or server["url"]
    ping_ok = False
    latency_ms = None
    last_error = None

    try:
        ping_result = ping3.ping(host, timeout=3)
        ping_ok = ping_result is not None and ping_result is not False
    except Exception:
        ping_ok = False

    http_ok = False
    started = time.perf_counter()
    try:
        response = requests.get(server["url"], timeout=5, headers={"User-Agent": "Server-Monitor/1.1"})
        latency_ms = round((time.perf_counter() - started) * 1000, 2)
        http_ok = 200 <= response.status_code < 500
    except Exception as exc:
        latency_ms = round((time.perf_counter() - started) * 1000, 2)
        http_ok = False
        last_error = str(exc)[:220]

    status = determine_status(ping_ok, http_ok)
    if status == "online" and http_ok:
        last_error = None

    with get_db() as conn:
        server_record = dict(server)
        server_record["latency_ms"] = latency_ms
        server_record["last_error"] = last_error
        record_status_change(conn, server_record, status, now)


def check_all_servers():
    with get_db() as conn:
        servers = conn.execute("SELECT * FROM servers").fetchall()
    for server in servers:
        check_server(dict(server))


def run_scheduler():
    schedule.every(30).seconds.do(check_all_servers)
    while True:
        schedule.run_pending()
        time.sleep(1)


if __name__ == "__main__":
    init_db()
    check_all_servers()
    threading.Thread(target=run_scheduler, daemon=True).start()
    app.run(debug=False, host="0.0.0.0", port=int(os.getenv("PORT", "5001")))
