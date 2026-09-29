from flask_restful import Resource
from flask import request, jsonify, send_file
from flask_security import auth_required, roles_required, current_user
from application.models import ExportLogs
from application.extensions import db, get_celery
import os
from datetime import datetime, timezone

class UserExportAPI(Resource):
    @auth_required("token")
    @roles_required("user")
    def post(self):
        celery = get_celery()
        # Ensure all timestamps generated in tasks are stored in UTC
        celery.send_task("export_user_parking_data", args=[current_user.id])
        return {
            "success": True,
            "message": "Export started. You'll be notified when it's done."
        }, 202


class UserExportListAPI(Resource):
    @auth_required("token")
    @roles_required("user")
    def get(self):
        logs = ExportLogs.query.filter_by(user_id=current_user.id).order_by(
            ExportLogs.export_time.desc()
        ).all()

        result = []
        for log in logs:
            # Make sure datetime is serialized to full UTC ISO format
            export_time_utc = log.export_time.replace(tzinfo=timezone.utc) if log.export_time else None
            result.append({
                "id": log.id,
                "created_at": export_time_utc.isoformat() if export_time_utc else None,
                "status": log.status,
                "download_url": f"/api/user/export/download/{log.id}" if log.status == "completed" else None
            })

        return {"success": True, "exports": result}, 200


class ExportDownloadAPI(Resource):
    @auth_required("token")
    @roles_required("user")
    def get(self, export_id):
        export_log = db.session.get(ExportLogs, export_id)

        if not export_log:
            return jsonify({"success": False, "message": "Export not found"}), 404

        if export_log.user_id != current_user.id:
            return jsonify({"success": False, "message": "Unauthorized"}), 403

        file_path = export_log.file_url
        if not os.path.exists(file_path):
            return jsonify({"success": False, "message": "File not found"}), 410

        return send_file(
            file_path,
            mimetype="text/csv",
            as_attachment=True,
            download_name=os.path.basename(file_path)
        )