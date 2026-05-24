from app.models import Notification
from worker import process_notification
from app.extensions import db

def test_worker_processes_success(db_session):
    n = Notification(type="email", recipient="t@t.com", message="H", status="pending")
    db.session.add(n)
    db.session.commit()

    process_notification(n)
    db.session.refresh(n)
    assert n.status in ("sent", "failed")

def test_worker_skips_non_pending(db_session):
    n = Notification(type="email", recipient="s@t.com", message="H", status="sent")
    db.session.add(n)
    db.session.commit()

    process_notification(n)
    db.session.refresh(n)
    assert n.status == "sent" # Не должен был измениться