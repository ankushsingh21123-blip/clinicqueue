# ClinicQueue

Full-stack clinic queue: Flask API + SQLite + single-page frontend. Issue a token to a patient, call the next patient, see the waiting list with estimated waits and the number served today.

AI-assisted practice project with synthetic data only. Built for a health-tech full-stack internship application.

API: `GET /api/health`, `GET /api/queue`, `POST /api/patients`, `POST /api/queue/next`, `POST /api/queue/reset`, `DELETE /api/patients/<id>`.

Run tests: `pip install flask pytest && pytest -q` (7 tests).
