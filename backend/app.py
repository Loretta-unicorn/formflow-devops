import os
import time
import psycopg2
from psycopg2.extras import RealDictCursor
from flask import Flask, request, jsonify

app = Flask(__name__)


def get_db_connection():
    return psycopg2.connect(
        host=os.environ.get("DB_HOST", "db"),
        port=int(os.environ.get("DB_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "formflow"),
        user=os.environ.get("POSTGRES_USER", "formflow_user"),
        password=os.environ.get("POSTGRES_PASSWORD", ""),
    )


def init_db(retries=15, delay=2):
    for attempt in range(1, retries + 1):
        try:
            conn = get_db_connection()
            with conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        CREATE TABLE IF NOT EXISTS submissions (
                            id SERIAL PRIMARY KEY,
                            name VARCHAR(120) NOT NULL,
                            message TEXT NOT NULL,
                            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                        );
                        """
                    )
            conn.close()
            return
        except Exception as exc:
            if attempt == retries:
                raise
            print(f"DB not ready yet (attempt {attempt}/{retries}): {exc}", flush=True)
            time.sleep(delay)


@app.route("/api/health", methods=["GET"])
def health():
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT 1;")
        conn.close()
        return jsonify({"status": "ok", "db": "connected"}), 200
    except Exception as exc:
        return jsonify({"status": "degraded", "db": str(exc)}), 503


@app.route("/api/items", methods=["GET"])
def list_items():
    conn = get_db_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "SELECT id, name, message, created_at FROM submissions ORDER BY id DESC;"
            )
            rows = cur.fetchall()
        return jsonify(rows), 200
    finally:
        conn.close()


@app.route("/api/items", methods=["POST"])
def create_item():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    message = (data.get("message") or "").strip()

    if not name or not message:
        return jsonify({"error": "Both 'name' and 'message' are required."}), 400

    conn = get_db_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO submissions (name, message) VALUES (%s, %s) RETURNING id, name, message, created_at;",
                    (name, message),
                )
                created = cur.fetchone()
        return jsonify(
            {
                "id": created[0],
                "name": created[1],
                "message": created[2],
                "created_at": str(created[3]),
            }
        ), 201
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
