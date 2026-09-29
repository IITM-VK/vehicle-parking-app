from app import create_app
from application.extensions import celery

app = create_app()

# Import so tasks register with the worker at startup
import application.tasks.scheduler
import application.tasks.export_tasks

if __name__ == "__main__":
    celery.start()