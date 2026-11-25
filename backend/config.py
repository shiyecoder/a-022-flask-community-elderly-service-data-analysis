import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'elder-care-secret-key-2026')
    # MySQL (连接虚拟机, 可通过环境变量覆盖)
    DB_HOST = os.environ.get('DB_HOST', '127.0.0.1')
    DB_PORT = int(os.environ.get('DB_PORT', 3306))
    DB_USER = os.environ.get('DB_USER', 'root')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', '123456')
    DB_NAME = os.environ.get('DB_NAME', 'elder_care')
    # Upload
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    # Kafka (连接虚拟机)
    KAFKA_SERVERS = os.environ.get('KAFKA_SERVERS', '127.0.0.1:9092')
