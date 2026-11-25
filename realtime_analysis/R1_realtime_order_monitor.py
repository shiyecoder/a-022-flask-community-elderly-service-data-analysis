"""
R1 实时分析 — 实时工单状态监控
Spark Streaming 从 Kafka 消费 service_order_topic 数据，
实时统计各状态工单数量，结果写入 spark_r1_order_status 表。
同时附带 R3(社区热度)、R5(人员工作量)、R6(服务类型分布) 的统计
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
    KAFKA_BOOTSTRAP_SERVERS, TOPIC_SERVICE_ORDER,
    MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DB,
    BATCH_INTERVAL
)


def get_mysql_conn():
    return pymysql.connect(
        host=MYSQL_HOST, port=MYSQL_PORT,
        user=MYSQL_USER, password=MYSQL_PASSWORD,
        database=MYSQL_DB, charset='utf8mb4'
    )


def update_order_status(records):
    """R1: 更新实时工单状态统计"""
    status_counts = {}
    for record in records:
        status = record.get('order_status', '待接单')
        status_counts[status] = status_counts.get(status, 0) + 1

    if not status_counts:
        return

    conn = get_mysql_conn()
    cur = conn.cursor()
    try:
        # 更新已有状态的计数（累加方式）
        for status, count in status_counts.items():
            cur.execute("""
                INSERT INTO spark_r1_order_status (order_status, count, update_time)
                VALUES (%s, %s, NOW())
                ON DUPLICATE KEY UPDATE count = count + %s, update_time = NOW()
            """, (status, count, count))
        conn.commit()
    finally:
        cur.close()
        conn.close()


def update_community_heat(records):
    """R3: 更新各社区实时服务热度"""
    heat = {}
    for record in records:
        name = record.get('community_name', '未知')
        heat[name] = heat.get(name, 0) + 1

    if not heat:
        return

    conn = get_mysql_conn()
    cur = conn.cursor()
    try:
        for name, count in heat.items():
            cur.execute("""
                INSERT INTO spark_r3_community_heat (community_name, order_count, update_time)
                VALUES (%s, %s, NOW())
                ON DUPLICATE KEY UPDATE order_count = order_count + %s, update_time = NOW()
            """, (name, count, count))
        conn.commit()
    finally:
        cur.close()
        conn.close()


def update_staff_workload(records):
    """R5: 更新服务人员实时工作量"""
    workload = {}
    for record in records:
        name = record.get('staff_name', '未知')
        if name not in workload:
            workload[name] = {'order_count': 0, 'completed': 0}
        workload[name]['order_count'] += 1
        if record.get('order_status') in ('已完成', '已评价'):
            workload[name]['completed'] += 1

    if not workload:
        return

    conn = get_mysql_conn()
    cur = conn.cursor()
    try:
        for name, data in workload.items():
            cur.execute("""
                INSERT INTO spark_r5_staff_workload (staff_name, order_count, completed_count, update_time)
                VALUES (%s, %s, %s, NOW())
                ON DUPLICATE KEY UPDATE
                    order_count = order_count + %s,
                    completed_count = completed_count + %s,
                    update_time = NOW()
            """, (name, data['order_count'], data['completed'],
                  data['order_count'], data['completed']))
        conn.commit()
    finally:
        cur.close()
        conn.close()


def update_service_dist(records):
    """R6: 更新实时服务类型分布"""
    dist = {}
    for record in records:
        stype = record.get('service_type', '未知')
        dist[stype] = dist.get(stype, 0) + 1

    if not dist:
        return

    conn = get_mysql_conn()
    cur = conn.cursor()
    try:
        for stype, count in dist.items():
            cur.execute("""
                INSERT INTO spark_r6_service_dist (service_type, count, update_time)
                VALUES (%s, %s, NOW())
                ON DUPLICATE KEY UPDATE count = count + %s, update_time = NOW()
            """, (stype, count, count))
        conn.commit()
    finally:
        cur.close()
        conn.close()


def process_order_rdd(rdd):
    """处理每个批次的工单数据 RDD"""
    records = rdd.collect()
    if not records:
        return
    print(f"[R1/R3/R5/R6] 收到工单数据 {len(records)} 条")

    parsed = []
    for r in records:
        try:
            parsed.append(json.loads(r[1]))
        except (json.JSONDecodeError, IndexError, TypeError):
            continue

    if parsed:
        update_order_status(parsed)
        update_community_heat(parsed)
        update_staff_workload(parsed)
        update_service_dist(parsed)


def run_kafka_python_fallback():
    """当 pyspark.streaming.kafka 不可用时, 使用 kafka-python 直接消费并入库"""
    servers = [s.strip() for s in KAFKA_BOOTSTRAP_SERVERS.split(',') if s.strip()]
    consumer = KafkaConsumer(
        TOPIC_SERVICE_ORDER,
        bootstrap_servers=servers,
        group_id='spark_order_consumer_fallback',
        auto_offset_reset='latest',
        value_deserializer=lambda v: json.loads(v.decode('utf-8'))
    )
    print("=" * 50)
    print("  R1/R3/R5/R6 Fallback 消费模式已启动")
    print(f"  Kafka Topic: {TOPIC_SERVICE_ORDER}")
    print(f"  批次间隔: {BATCH_INTERVAL}s")
    print("=" * 50)

    batch = []
    last_flush = time.time()
    while True:
        msg_pack = consumer.poll(timeout_ms=1000, max_records=500)
        for _, messages in msg_pack.items():
            for m in messages:
                if isinstance(m.value, dict):
                    batch.append(m.value)

        now = time.time()
        if batch and (now - last_flush >= BATCH_INTERVAL):
            print(f"[R1/R3/R5/R6-Fallback] 收到工单数据 {len(batch)} 条")
            update_order_status(batch)
            update_community_heat(batch)
            update_staff_workload(batch)
            update_service_dist(batch)
            batch = []
            last_flush = now


def main():
    if SPARK_KAFKA_READY:
        sc = SparkContext(appName="R1_RealtimeOrderMonitor")
        sc.setLogLevel("WARN")
        ssc = StreamingContext(sc, BATCH_INTERVAL)

        # 从 Kafka 消费 service_order_topic
        kafka_params = {
            "bootstrap.servers": KAFKA_BOOTSTRAP_SERVERS,
            "group.id": "spark_order_consumer",
            "auto.offset.reset": "latest"
        }

        order_stream = KafkaUtils.createDirectStream(
            ssc, [TOPIC_SERVICE_ORDER], kafka_params
        )

        order_stream.foreachRDD(process_order_rdd)

        print("=" * 50)
        print("  R1 实时工单监控已启动")
        print(f"  Kafka Topic: {TOPIC_SERVICE_ORDER}")
        print(f"  批次间隔: {BATCH_INTERVAL}s")
        print("=" * 50)

        ssc.start()
        ssc.awaitTermination()
    else:
        run_kafka_python_fallback()


if __name__ == "__main__":
    main()
