import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'images')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max upload

    # Render.com uses DATABASE_URL with postgres:// prefix,
    # SQLAlchemy 2.x requires postgresql://
    _db_url = os.environ.get('DATABASE_URL', 'sqlite:///banhang.db')
    if _db_url.startswith('postgres://'):
        _db_url = _db_url.replace('postgres://', 'postgresql://', 1)
    SQLALCHEMY_DATABASE_URI = _db_url

    # Ngân Lượng Configuration (Sandbox)
    NGANLUONG_URL = os.environ.get(
        'NGANLUONG_URL',
        'https://sandbox.nganluong.vn:8088/nl35/checkout.api.nganluong.post.php'
    )
    NGANLUONG_MERCHANT_ID = os.environ.get('NGANLUONG_MERCHANT_ID', '')
    NGANLUONG_MERCHANT_PASSWORD = os.environ.get('NGANLUONG_MERCHANT_PASSWORD', '')
    NGANLUONG_RECEIVER_EMAIL = os.environ.get('NGANLUONG_RECEIVER_EMAIL', '')
