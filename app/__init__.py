import logging
import sys
from flask import Flask
from app.config import Config
from app.extensions import db, migrate

def setup_logging():
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(logging.INFO)

def create_app(config_class=Config):
    setup_logging()
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)

    from app.api.notifications import bp as notifications_bp
    app.register_blueprint(notifications_bp, url_prefix="/api/v1")

    return app