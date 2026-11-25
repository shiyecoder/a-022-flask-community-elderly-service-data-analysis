"""
Kafka 实时数据生产者
每隔几秒向 Kafka 发送模拟的实时数据:
  - service_order_topic : 新增工单数据 (每3-5秒1条)
  - health_monitor_topic: 健康监测数据 (每2-3秒1条)
  - alert_topic         : 告警信息     (每10-15秒1条)

运行方式: python realtime_producer.py
需要 Kafka 已启动并创建对应 Topic
"""
import json
import time
import random
import datetime
import threading
import os

from kafka import KafkaProducer

# ============================================================
# 配置
# ============================================================
KAFKA_SERVERS = os.environ.get('KAFKA_SERVERS', '192.168.1.195:9092')

TOPIC_ORDER = 'service_order_topic'
TOPIC_HEALTH = 'health_monitor_topic'
TOPIC_ALERT = 'alert_topic'

# 模拟数据池 —— 从数据库中获取或直接预定义
COMMUNITIES = [
    {'id': i+1, 'name': name} for i, name in enumerate([
        '阳光社区','和平社区','幸福社区','康乐社区','安居社区',
        '温馨社区','祥和社区','富强社区','民安社区','永安社区',
        '长青社区','福寿社区','慈爱社区','同心社区','惠民社区',
        '春晖社区','德馨社区','仁和社区','新华社区','瑞祥社区'
    ])
]

ELDER_NAMES = [
    '张淑芬','李桂兰','王秀英','赵玉珍','刘淑华','陈桂香','杨翠花','周凤英',
    '吴美玲','孙建华','朱明德','马文才','胡志强','林金发','郭德贵','何秀珍',
    '高玉芬','罗建国','梁秀梅','宋德明','韩淑娟','唐志远','邓桂芳','冯建设',
]

STAFF_NAMES = [
    '张护士','李医生','王阿姨','赵师傅','刘护工','陈医师','杨护理','周阿姨',
    '吴师傅','孙护士','朱护工','马护理','胡阿姨','林师傅','郭护士','何护工',
]

SERVICE_TYPES = ['家政保洁', '送餐服务', '医疗护理', '康复理疗', '心理咨询', '陪伴聊天', '代办跑腿', '紧急救援']
ORDER_STATUSES = ['待接单', '进行中', '已完成', '已完成', '已完成', '已评价', '已评价']  # 完成和已评价概率更高
ALERT_TYPES = ['心率异常', '血压异常', '血糖异常', '体温异常', '血氧异常', '跌倒检测', 'SOS求助']
ALERT_LEVELS = ['一般', '一般', '一般', '严重', '严重', '紧急']  # 一般概率更高


# ============================================================
# 初始化 Kafka Producer
# ============================================================
def create_producer():
    return KafkaProducer(
        bootstrap_servers=KAFKA_SERVERS,
        value_serializer=lambda v: json.dumps(v, ensure_ascii=False, default=str).encode('utf-8'),
        key_serializer=lambda k: k.encode('utf-8') if k else None,
    )


# ============================================================
# 数据生成函数
# ============================================================
def generate_order():
    """生成一条模拟工单数据"""
    community = random.choice(COMMUNITIES)
    now = datetime.datetime.now()
    return {
        'elder_id': random.randint(1, 5000),
        'elder_name': random.choice(ELDER_NAMES),
        'community_id': community['id'],
        'community_name': community['name'],
        'service_type': random.choice(SERVICE_TYPES),
        'staff_id': random.randint(1, 200),
        'staff_name': random.choice(STAFF_NAMES),
        'order_status': random.choice(ORDER_STATUSES),
        'cost': round(random.uniform(30, 300), 2),
        'create_time': now.strftime('%Y-%m-%d %H:%M:%S'),
    }


def generate_health_monitor():
    """生成一条模拟健康监测数据"""
    community = random.choice(COMMUNITIES)
    is_abnormal = random.random() < 0.15  # 15%异常率

    if is_abnormal:
        # 生成异常数据
        heart_rate = random.choice([random.randint(35, 50), random.randint(110, 160)])
        systolic_bp = random.choice([random.randint(60, 85), random.randint(155, 210)])
        diastolic_bp = random.choice([random.randint(40, 55), random.randint(95, 130)])
        blood_sugar = random.choice([round(random.uniform(2.0, 3.5), 1), round(random.uniform(10.0, 18.0), 1)])
        body_temperature = random.choice([round(random.uniform(34.5, 35.5), 1), round(random.uniform(38.0, 40.0), 1)])
        spo2 = random.randint(80, 92)
    else:
        # 正常数据
        heart_rate = random.randint(60, 100)
        systolic_bp = random.randint(90, 140)
        diastolic_bp = random.randint(60, 90)
        blood_sugar = round(random.uniform(3.9, 7.8), 1)
        body_temperature = round(random.uniform(36.0, 37.3), 1)
        spo2 = random.randint(95, 100)

    return {
        'elder_id': random.randint(1, 5000),
        'elder_name': random.choice(ELDER_NAMES),
        'community_id': community['id'],
        'community_name': community['name'],
        'heart_rate': heart_rate,
        'systolic_bp': systolic_bp,
        'diastolic_bp': diastolic_bp,
        'blood_sugar': blood_sugar,
        'body_temperature': body_temperature,
        'spo2': spo2,
        'is_abnormal': 1 if is_abnormal else 0,
        'monitor_time': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    }


def generate_alert():
    """生成一条模拟告警信息"""
    community = random.choice(COMMUNITIES)
    return {
        'elder_id': random.randint(1, 5000),
        'elder_name': random.choice(ELDER_NAMES),
        'community_id': community['id'],
        'community_name': community['name'],
        'alert_type': random.choice(ALERT_TYPES),
        'alert_level': random.choice(ALERT_LEVELS),
        'handle_status': '待处理',
        'alert_time': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    }


# ============================================================
# 生产者线程
# ============================================================
def produce_orders(producer):
    """持续发送工单数据到 Kafka"""
    count = 0
    while True:
        data = generate_order()
        producer.send(TOPIC_ORDER, key=str(data['community_id']), value=data)
        count += 1
        if count % 10 == 0:
            print(f"[Order Producer] 已发送 {count} 条工单数据")
        time.sleep(random.uniform(3, 5))  # 每3-5秒1条


def produce_health_monitors(producer):
    """持续发送健康监测数据到 Kafka"""
    count = 0
    while True:
        data = generate_health_monitor()
        producer.send(TOPIC_HEALTH, key=str(data['elder_id']), value=data)
        count += 1
        if count % 10 == 0:
            print(f"[Health Producer] 已发送 {count} 条健康监测数据")
        time.sleep(random.uniform(2, 3))  # 每2-3秒1条


def produce_alerts(producer):
    """持续发送告警数据到 Kafka"""
    count = 0
    while True:
        data = generate_alert()
        producer.send(TOPIC_ALERT, key=str(data['community_id']), value=data)
        count += 1
        if count % 5 == 0:
            print(f"[Alert Producer] 已发送 {count} 条告警数据")
        time.sleep(random.uniform(10, 15))  # 每10-15秒1条


# ============================================================
# 主函数
# ============================================================
def main():
    print("=" * 60)
    print("  Kafka 实时数据生产者启动中...")
    print(f"  Kafka 地址: {KAFKA_SERVERS}")
    print(f"  Topics: {TOPIC_ORDER}, {TOPIC_HEALTH}, {TOPIC_ALERT}")
    print("=" * 60)

    producer = create_producer()

    # 启动3个生产者线程
    t1 = threading.Thread(target=produce_orders, args=(producer,), daemon=True)
    t2 = threading.Thread(target=produce_health_monitors, args=(producer,), daemon=True)
    t3 = threading.Thread(target=produce_alerts, args=(producer,), daemon=True)

    t1.start()
    t2.start()
    t3.start()

    print("\n所有生产者线程已启动，按 Ctrl+C 停止\n")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n正在关闭 Kafka Producer...")
        producer.flush()
        producer.close()
        print("已关闭")


if __name__ == '__main__':
    main()
