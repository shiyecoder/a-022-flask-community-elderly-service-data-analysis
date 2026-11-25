"""
R2 实时分析 — 实时健康异常告警
Spark Streaming 从 Kafka 消费 health_monitor_topic 和 alert_topic，
监测健康数据异常，生成告警并写入 spark_r2_alert_list 和 spark_r4_alert_level 表。
"""
import json
import time
import pymysql
from pyspark import SparkContext
from pyspark.streaming import StreamingContext
try:
    from pyspark.streaming.kafka import KafkaUtils
    SPARK_KAFKA_READY = True
except ImportError:
    KafkaUtils = None
    SPARK_KAFKA_READY = False
    from kafka import KafkaConsumer
from kafka_config import (
    KAFKA_BOOTSTRAP_SERVERS, TOPIC_HEALTH_MONITOR, TOPIC_ALERT,
    MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DB,
    BATCH_INTERVAL
)


def get_mysql_conn():
    return pymysql.connect(
        host=MYSQL_HOST, port=MYSQL_PORT,
        user=MYSQL_USER, password=MYSQL_PASSWORD,
        database=MYSQL_DB, charset='utf8mb4'
    )


def process_health_data(records):
    """处理健康监测数据，检测异常并生成告警"""
    alerts_to_insert = []
    for record in records:
        if record.get('is_abnormal') == 1:
            alerts_to_insert.append({
                'elder_name': record.get('elder_name', '未知'),
                'community_name': record.get('community_name', '未知'),
                'alert_type': detect_alert_type(record),
                'alert_level': determine_alert_level(record),
                'alert_time': record.get('monitor_time', ''),
            })

    if not alerts_to_insert:
        return

    conn = get_mysql_conn()
    cur = conn.cursor()
    try:
        for alert in alerts_to_insert:
            # R2: 写入告警列表
            cur.execute("""
                INSERT INTO spark_r2_alert_list
                    (elder_name, community_name, alert_type, alert_level, alert_time, update_time)
                VALUES (%s, %s, %s, %s, %s, NOW())
            """, (alert['elder_name'], alert['community_name'],
                  alert['alert_type'], alert['alert_level'], alert['alert_time']))

        # 只保留最近 50 条告警
        cur.execute("""
            DELETE FROM spark_r2_alert_list
            WHERE id NOT IN (SELECT id FROM (SELECT id FROM spark_r2_alert_list ORDER BY alert_time DESC LIMIT 50) t)
        """)

        conn.commit()
    finally:
        cur.close()
        conn.close()


def process_alert_data(records):
    """R4: 处理告警数据，更新告警级别分布"""
    level_counts = {}
    for record in records:
        level = record.get('alert_level', '一般')
        level_counts[level] = level_counts.get(level, 0) + 1

    if not level_counts:
        return

    conn = get_mysql_conn()
    cur = conn.cursor()
    try:
        for level, count in level_counts.items():
            cur.execute("""
                INSERT INTO spark_r4_alert_level (alert_level, count, update_time)
                VALUES (%s, %s, NOW())
                ON DUPLICATE KEY UPDATE count = count + %s, update_time = NOW()
            """, (level, count, count))
        conn.commit()
    finally:
        cur.close()
        conn.close()


def detect_alert_type(record):
    """根据健康数据判断告警类型"""
    hr = record.get('heart_rate', 75)
    sbp = record.get('systolic_bp', 120)
    bs = record.get('blood_sugar', 5.0)
    temp = record.get('body_temperature', 36.5)
    spo2 = record.get('spo2', 98)

    if hr < 50 or hr > 120:
        return '心率异常'
    if sbp > 160 or sbp < 80:
        return '血压异常'
    if bs > 11.0 or bs < 3.0:
        return '血糖异常'
    if temp > 38.0 or temp < 35.0:
        return '体温异常'
    if spo2 < 90:
        return '血氧异常'
    return '综合异常'


def determine_alert_level(record):
    """根据异常严重程度判断告警级别"""
    hr = record.get('heart_rate', 75)
    sbp = record.get('systolic_bp', 120)
    spo2 = record.get('spo2', 98)

    if hr < 40 or hr > 150 or sbp > 200 or spo2 < 85:
        return '紧急'
    if hr < 50 or hr > 130 or sbp > 180 or spo2 < 90:
        return '严重'
    return '一般'


def process_health_rdd(rdd):
    records = rdd.collect()
    if not records:
        return
    print(f"[R2] 收到健康监测数据 {len(records)} 条")
    parsed = []
    for r in records:
        try:
            parsed.append(json.loads(r[1]))
        except (json.JSONDecodeError, IndexError, TypeError):
            continue
    if parsed:
        process_health_data(parsed)


def process_alert_rdd(rdd):
    records = rdd.collect()
    if not records:
        return
    print(f"[R4] 收到告警数据 {len(records)} 条")
    parsed = []
    for r in records:
        try:
            parsed.append(json.loads(r[1]))
        except (json.JSONDecodeError, IndexError, TypeError):
            continue
    if parsed:
        process_alert_data(parsed)


def run_kafka_python_fallback():
    """当 pyspark.streaming.kafka 不可用时, 使用 kafka-python 直接消费并入库"""
    servers = [s.strip() for s in KAFKA_BOOTSTRAP_SERVERS.split(',') if s.strip()]
    health_consumer = KafkaConsumer(
        TOPIC_HEALTH_MONITOR,
        bootstrap_servers=servers,
        group_id='spark_health_consumer_fallback',
        auto_offset_reset='latest',
        value_deserializer=lambda v: json.loads(v.decode('utf-8'))
    )
    alert_consumer = KafkaConsumer(
        TOPIC_ALERT,
        bootstrap_servers=servers,
        group_id='spark_alert_consumer_fallback',
        auto_offset_reset='latest',
        value_deserializer=lambda v: json.loads(v.decode('utf-8'))
    )

    print("=" * 50)
    print("  R2/R4 Fallback 消费模式已启动")
    print(f"  Kafka Topics: {TOPIC_HEALTH_MONITOR}, {TOPIC_ALERT}")
    print(f"  批次间隔: {BATCH_INTERVAL}s")
    print("=" * 50)

    health_batch = []
    alert_batch = []
    last_flush = time.time()

    while True:
        health_pack = health_consumer.poll(timeout_ms=500, max_records=500)
        for _, messages in health_pack.items():
            for m in messages:
                if isinstance(m.value, dict):
                    health_batch.append(m.value)

        alert_pack = alert_consumer.poll(timeout_ms=500, max_records=500)
        for _, messages in alert_pack.items():
            for m in messages:
                if isinstance(m.value, dict):
                    alert_batch.append(m.value)

        now = time.time()
        if now - last_flush >= BATCH_INTERVAL:
            if health_batch:
                print(f"[R2-Fallback] 收到健康监测数据 {len(health_batch)} 条")
                process_health_data(health_batch)
                health_batch = []
            if alert_batch:
                print(f"[R4-Fallback] 收到告警数据 {len(alert_batch)} 条")
                process_alert_data(alert_batch)
                alert_batch = []
            last_flush = now


def main():
    if SPARK_KAFKA_READY:
        sc = SparkContext(appName="R2_HealthAlert")
        sc.setLogLevel("WARN")
        ssc = StreamingContext(sc, BATCH_INTERVAL)

        kafka_params = {
            "bootstrap.servers": KAFKA_BOOTSTRAP_SERVERS,
            "group.id": "spark_health_consumer",
            "auto.offset.reset": "latest"
        }

        # 消费健康监测数据
        health_stream = KafkaUtils.createDirectStream(
            ssc, [TOPIC_HEALTH_MONITOR], kafka_params
        )
        health_stream.foreachRDD(process_health_rdd)

        # 消费告警数据
        kafka_params_alert = dict(kafka_params)
        kafka_params_alert["group.id"] = "spark_alert_consumer"
        alert_stream = KafkaUtils.createDirectStream(
            ssc, [TOPIC_ALERT], kafka_params_alert
        )
        alert_stream.foreachRDD(process_alert_rdd)

        print("=" * 50)
        print("  R2/R4 实时健康告警监控已启动")
        print(f"  Kafka Topics: {TOPIC_HEALTH_MONITOR}, {TOPIC_ALERT}")
        print(f"  批次间隔: {BATCH_INTERVAL}s")
        print("=" * 50)

        ssc.start()
        ssc.awaitTermination()
    else:
        run_kafka_python_fallback()


if __name__ == "__main__":
    main()
