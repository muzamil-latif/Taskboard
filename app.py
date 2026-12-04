"""Taskboard: a small but realistic web app for practising DevOps.

Python + Flask API, PostgreSQL database, simple web page, Prometheus metrics.
You do NOT need to modify this file. Your job is to build, ship and run it.
"""
import os
import time

import psycopg2
from psycopg2.extras import RealDictCursor
from flask import Flask, Response, g, jsonify, request, send_from_directory
from prometheus_client import (CONTENT_TYPE_LATEST, Counter, Histogram,
                               generate_latest)

app = Flask(__name__, static_folder="static")

APP_VERSION = os.getenv("APP_VERSION", "1.0.0")

REQUEST_COUNT = Counter(
    "http_requests_total", "Total HTTP requests", ["method", "endpoint", "status"]
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds", "Request latency in seconds", ["endpoint"]
)

_schema_ready = False


def get_conn():
    """Open a database connection using environment variables."""
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "taskboard"),
        user=os.getenv("DB_USER", "taskboard"),
        password=os.getenv("DB_PASSWORD", "taskboard"),
        connect_timeout=3,
    )


def ensure_schema(conn):
    """Create the tasks table the first time the app talks to the database."""
    global _schema_ready
    if _schema_ready:
        return
    with conn.cursor() as cur:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id SERIAL PRIMARY KEY,
                title TEXT NOT NULL,
                done BOOLEAN NOT NULL DEFAULT FALSE,
                created_at TIMESTAMP NOT NULL DEFAULT NOW()
            )
            """
        )
    conn.commit()
    _schema_ready = True


# ---------- metrics for Prometheus ----------
@app.before_request
def start_timer():
    g.start = time.time()


@app.after_request
def record_metrics(response):
    endpoint = request.endpoint or "unknown"
    if endpoint != "metrics":
        REQUEST_COUNT.labels(request.method, endpoint, response.status_code).inc()
        REQUEST_LATENCY.labels(endpoint).observe(time.time() - g.get("start", time.time()))
    return response


# ---------- health endpoints (Kubernetes probes use these) ----------
@app.route("/health")
def health():
    """Liveness: is the process running? Does not touch the database."""
    return jsonify(status="ok")


@app.route("/ready")
def ready():
    """Readiness: can the app reach the database?"""
    try:
        conn = get_conn()
        ensure_schema(conn)
        conn.close()
        return jsonify(status="ready")
    except Exception as exc:
        return jsonify(status="not ready", error=str(exc)), 503


@app.route("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


@app.route("/api/version")
def version():
    return jsonify(version=APP_VERSION)


# ---------- the actual app ----------
@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.route("/api/tasks", methods=["GET"])
def list_tasks():
    conn = get_conn()
    try:
        ensure_schema(conn)
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT id, title, done FROM tasks ORDER BY id DESC")
            return jsonify(cur.fetchall())
    finally:
        conn.close()


@app.route("/api/tasks", methods=["POST"])
def create_task():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify(error="title is required"), 400
    if len(title) > 200:
        return jsonify(error="title must be 200 characters or fewer"), 400
    conn = get_conn()
    try:
        ensure_schema(conn)
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "INSERT INTO tasks (title) VALUES (%s) RETURNING id, title, done",
                (title,),
            )
            task = cur.fetchone()
        conn.commit()
        return jsonify(task), 201
    finally:
        conn.close()


@app.route("/api/tasks/<int:task_id>", methods=["PATCH"])
def toggle_task(task_id):
    conn = get_conn()
    try:
        ensure_schema(conn)
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "UPDATE tasks SET done = NOT done WHERE id = %s RETURNING id, title, done",
                (task_id,),
            )
            task = cur.fetchone()
        conn.commit()
        if task is None:
            return jsonify(error="not found"), 404
        return jsonify(task)
    finally:
        conn.close()


@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    conn = get_conn()
    try:
        ensure_schema(conn)
        with conn.cursor() as cur:
            cur.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
            deleted = cur.rowcount
        conn.commit()
        if deleted == 0:
            return jsonify(error="not found"), 404
        return "", 204
    finally:
        conn.close()


if __name__ == "__main__":
    # Local development only. In containers we use gunicorn (see README).
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8080")))
