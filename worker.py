import logging
import random
import time
from app import create_app
from app.extensions import db
from app.models import Notification

logger = logging.getLogger(__name__)

def process_notification(notification):
    if notification.status != "pending":
        return
        
    logger.info(f"Worker processing notification_id={notification.id}")
    try:
        # Имитация отправки (80% успех)
        if random.random() < 0.8:
            notification.status = "sent"
            logger.info(f"Notification sent successfully | id={notification.id}")
        else:
            raise Exception("Simulated delivery failure")
    except Exception as exc:
        logger.error(f"Notification failed | id={notification.id} | error={str(exc)}")
        notification.status = "failed"
        notification.error_text = str(exc)
    
    db.session.commit()

def run_worker():
    app = create_app()
    logger.info("Worker process started. Polling database...")
    while True:
        with app.app_context():
            # Забираем самую старую задачу из очереди
            notification = Notification.query.filter_by(status="pending")\
                                             .order_by(Notification.created_at.asc())\
                                             .first()
            if notification:
                process_notification(notification)
            else:
                time.sleep(2) # Ждем появления новых задач

if __name__ == "__main__":
    run_worker()