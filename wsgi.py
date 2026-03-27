"""WSGI entry point for production deployment."""

from app import app, init_db

init_db()

with app.app_context():
    from seed import seed
    seed()

if __name__ == '__main__':
    app.run()
