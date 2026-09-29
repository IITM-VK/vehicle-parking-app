# services/utility_service.py
import os
from flask import current_app, send_file
from sqlalchemy import text
from application.extensions import db

def get_health_status():
    try:
        db.session.execute(text("SELECT 1"))
        return {"status": "healthy"}, 200
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}, 500


def get_manifest():
    manifest_path = os.path.join(current_app.root_path, "static", "manifest.json")
    if os.path.exists(manifest_path):
        return send_file(manifest_path, mimetype="application/json")
    return {"message": "Manifest not found"}, 404


def get_service_worker():
    sw_path = os.path.join(current_app.root_path, "static", "service-worker.js")
    if os.path.exists(sw_path):
        return send_file(sw_path, mimetype="application/javascript")
    return {"message": "Service Worker not found"}, 404


def get_settings():
    # In future: Fetch from DB or .env
    return {
        "maintenance_mode": False,
        "enable_pwa": True
    }, 200


def update_settings(data):
    # This is placeholder logic
    return {
        "message": "Settings updated",
        "settings": data
    }, 200


def get_database_backup():
    import os
    if os.getenv("FLASK_ENV") == "production":
        return {"error": "Database backup disabled in production. Use server-side backup."}, 403

    db_path = current_app.config.get("SQLALCHEMY_DATABASE_URI", "").replace("sqlite:///", "")
    if not os.path.exists(db_path):
        return {"error": "Database file not found"}, 404
    return send_file(db_path, download_name="backup.db", as_attachment=True)
# This function assumes the database is SQLite. For other databases, implement appropriate backup logic.