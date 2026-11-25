"""
数据生成器配置文件
集中管理数据库连接和生成参数
"""

# MySQL 数据库连接
DB_CONFIG = {
    'host': '127.0.0.1',
    'port': 3306,
    'user': 'root',
    'password': '123456',
    'database': 'elder_care',
    'charset': 'utf8mb4'
}

# Kafka 配置
KAFKA_CONFIG = {
    'bootstrap_servers': '127.0.0.1:9092',
    'topics': {
        'order': 'service_order_topic',
        'health': 'health_monitor_topic',
        'alert': 'alert_topic',
    }
}

# 数据量配置（可按需调整）
DATA_VOLUME = {
    'community': 20,
    'staff': 200,
    'elder': 5000,
    'health_record': 5000,
    'service_item': 30,
    'service_order': 30000,
    'evaluation': 20000,
    'health_monitor': 15000,
    'activity': 100,
    'activity_record': 8000,
    'alert': 3000,
    'cost': 20000,
}

# 业务常量
SERVICE_TYPES = ['家政保洁', '送餐服务', '医疗护理', '康复理疗', '心理咨询', '陪伴聊天', '代办跑腿', '紧急救援']
SERVICE_TYPE_WEIGHTS = [20, 18, 15, 10, 8, 15, 10, 4]

ALERT_TYPES = ['心率异常', '血压异常', '血糖异常', '体温异常', '血氧异常', '跌倒检测', 'SOS求助']
ALERT_LEVELS = ['一般', '严重', '紧急']
ALERT_LEVEL_WEIGHTS = [50, 35, 15]

DISTRICTS = ['东城区', '西城区', '朝阳区', '海淀区', '丰台区']
COMMUNITY_NAMES = [
    '阳光社区', '和平社区', '幸福社区', '康乐社区', '安居社区',
    '温馨社区', '祥和社区', '富强社区', '民安社区', '永安社区',
    '长青社区', '福寿社区', '慈爱社区', '同心社区', '惠民社区',
    '春晖社区', '德馨社区', '仁和社区', '新华社区', '瑞祥社区'
]
