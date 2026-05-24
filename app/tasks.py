import logging
import random

from celery.exceptions import MaxRetriesExceededError

from app.extensions import celery, db
from app.models import Notification

logger = logging.getLogger(__name__)


@celery.task(bind=True, max_retries=3, default_retry_delay=60)
def send_notification_task(self, notification_id):
    """Имитация отправки уведомления."""
    logger.info("Worker processing notification_id=%s", notification_id)

    notification = db.session.get(Notification, notification_id)
    if not notification:
        logger.error("Notification not found: %s", notification_id)
        return

    try:
        # Имитация отправки: 80% успех
        if random.random() < 0.8:
            notification.status = "sent"
            notification.error_text = None
            logger.info(
                "Notification sent successfully | id=%s type=%s recipient=%s",
                notification.id, notification.type, notification.recipient,
            )
        else:
            raise Exception("Simulated delivery failure")

    except Exception as exc:
        logger.exception("Notification failed | id=%s", notification_id)
        notification.status = "failed"
        notification.error_text = str(exc)
        db.session.commit()

        try:
            raise self.retry(exc=exc)
        except MaxRetriesExceededError:
            logger.error(
                "Max retries exceeded for notification_id=%s", notification_id
            )
        return

    db.session.commit()
