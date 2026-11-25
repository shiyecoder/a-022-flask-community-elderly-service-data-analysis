"""
Kafka 与 MySQL 配置
"""
import os

# Kafka 配置
KAFKA_BOOTSTRAP_SERVERS = os.environ.get('KAFKA_SERVERS', 'localhost:9092')

# Kafka Topic
TOPIC_SERVICE_ORDER = 'service_order_topic'
TOPIC_HEALTH_MONITOR = 'health_monitor_topic'
TOPIC_ALERT = 'alert_topic'

# MySQL 配置
MYSQL_HOST = os.environ.get('DB_HOST', '127.0.0.1')
MYSQL_PORT = int(os.environ.get('DB_PORT', 3306))
MYSQL_USER = os.environ.get('DB_USER', 'root')
MYSQL_PASSWORD = os.environ.get('DB_PASSWORD', '123456')
MYSQL_DB = os.environ.get('DB_NAME', 'elder_care')

# Spark Streaming 批次间隔（秒）
BATCH_INTERVAL = 10
