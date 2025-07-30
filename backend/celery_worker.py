from app import create_app
from application.extensions import celery



app = create_app()

with app.app_context():
    from application.tasks.export_tasks import register_export_tasks
    from application.tasks.scheduler import register_scheduler_tasks
    register_export_tasks()
    register_scheduler_tasks()

if __name__ == "__main__":
    try:
        celery.start()
    except Exception as e:
        print(f"[ERROR] Failed to start Celery worker: {e}")

