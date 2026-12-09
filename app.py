"""ClinicQueue: full-stack clinic queue (Flask API + SQLite + single-page frontend).

Issue a token to a patient, call the next patient, show the waiting list with an
estimated wait and a served count for the day. Synthetic demo only, no accounts.
AI-assisted practice project for a health-tech full-stack role.
"""
import os
import sqlite3
from flask import Flask, g, jsonify, request, Response
from page import PAGE

AVG_MINUTES = 8


def create_app(db_path=None):
    app = Flask(__name__)
    app.config["DB_PATH"] = db_path or os.environ.get("CLINICQUEUE_DB", "/tmp/clinicqueue.db")

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DB_PATH"])
            g.db.row_factory = sqlite3.Row
            g.db.executescript(
                "CREATE TABLE IF NOT EXISTS patients(id INTEGER PRIMARY KEY, name TEXT NOT NULL, token INTEGER NOT NULL, status TEXT NOT NULL DEFAULT 'waiting');")
        return g.db

    @app.teardown_appcontext
    def close(_e):
        c = g.pop("db", None)
        if c is not None:
            c.close()

    def err(m, code=400):
        return jsonify({"error": m}), code

    def queue():
        waiting = db().execute("SELECT * FROM patients WHERE status='waiting' ORDER BY token").fetchall()
        served = db().execute("SELECT COUNT(*) n FROM patients WHERE status='served'").fetchone()["n"]
        return {"waiting": [{"token": r["token"], "name": r["name"],
                             "estimated_wait_minutes": i * AVG_MINUTES} for i, r in enumerate(waiting)],
                "waiting_count": len(waiting), "served_today": served,
                "average_minutes_per_patient": AVG_MINUTES}

    @app.get("/")
    def index():
        return Response(PAGE, mimetype="text/html")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "service": "clinicqueue"})

    @app.get("/api/queue")
    def get_queue():
        return jsonify(queue())

    @app.post("/api/patients")
    def add_patient():
        name = str((request.get_json(silent=True) or {}).get("name", "")).strip()
        if not name or len(name) > 40:
            return err("name required (max 40 chars)")
        last = db().execute("SELECT COALESCE(MAX(token),0) t FROM patients").fetchone()["t"]
        cur = db().execute("INSERT INTO patients(name,token) VALUES (?,?)", (name, last + 1))
        db().commit()
        return jsonify({"token": last + 1, "name": name, "status": "waiting"}), 201

    @app.post("/api/queue/next")
    def call_next():
        row = db().execute("SELECT * FROM patients WHERE status='waiting' ORDER BY token LIMIT 1").fetchone()
        if not row:
            return err("nobody is waiting", 404)
        db().execute("UPDATE patients SET status='served' WHERE id=?", (row["id"],))
        db().commit()
        out = queue()
        out["called"] = {"token": row["token"], "name": row["name"]}
        return jsonify(out)

    @app.delete("/api/patients/<int:pid>")
    def remove(pid):
        cur = db().execute("DELETE FROM patients WHERE id=? AND status='waiting'", (pid,))
        db().commit()
        return (jsonify({"removed": pid}) if cur.rowcount else err("not found", 404))

    @app.post("/api/queue/reset")
    def reset():
        db().execute("DELETE FROM patients")
        db().commit()
        return jsonify(queue())

    return app


app = create_app()

if __name__ == "__main__":
    app.run()
