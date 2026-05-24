from app import create_app
from app.extensions import db

app = create_app()

# Создание контекста приложения и таблиц в БД при старте
with app.app_context():
    from app import models
    db.create_all()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5007, debug=True)