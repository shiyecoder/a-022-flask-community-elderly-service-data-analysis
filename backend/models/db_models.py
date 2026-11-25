"""
数据库模型定义
定义系统中所有数据表的字段映射（用于文档化和数据校验参考）
本项目使用原生 SQL 操作数据库，此文件作为表结构的 Python 映射说明
"""

# ============================================================
# 系统用户表
# ============================================================
SYS_USER = {
    'table': 'sys_user',
    'fields': {
        'id': 'INT AUTO_INCREMENT PRIMARY KEY',
        'username': 'VARCHAR(50) NOT NULL UNIQUE',
        'password': 'VARCHAR(200) NOT NULL',
        'nickname': 'VARCHAR(50)',
        'avatar': 'VARCHAR(500)',
        'role': "VARCHAR(20) DEFAULT 'user'",
        'status': 'TINYINT DEFAULT 1',
        'create_time': 'DATETIME',
        'update_time': 'DATETIME',
    }
}

# ============================================================
# 12 张核心业务表
# ============================================================
COMMUNITY_INFO = {
    'table': 'community_info',
    'primary_key': 'community_id',
    'fields': ['community_id', 'community_name', 'district', 'elder_count',
               'staff_count', 'area', 'establish_date'],
    'description': '社区信息表 (约20条)',
}

ELDER_INFO = {
    'table': 'elder_info',
    'primary_key': 'elder_id',
    'fields': ['elder_id', 'name', 'gender', 'age', 'community_id',
               'health_level', 'living_status', 'education',
               'has_medical_insurance', 'register_time'],
    'description': '老人信息表 (约5000条)',
}

STAFF_INFO = {
    'table': 'staff_info',
    'primary_key': 'staff_id',
    'fields': ['staff_id', 'name', 'gender', 'age', 'community_id',
               'service_category', 'skill_level', 'hire_date', 'status'],
    'description': '服务人员表 (约200条)',
}

SERVICE_ITEM = {
    'table': 'service_item',
    'primary_key': 'item_id',
    'fields': ['item_id', 'service_type', 'item_name', 'unit_price',
               'duration_estimate', 'is_active'],
    'description': '服务项目表 (约30条)',
}

SERVICE_ORDER = {
    'table': 'service_order',
    'primary_key': 'order_id',
    'fields': ['order_id', 'elder_id', 'community_id', 'item_id',
               'service_type', 'staff_id', 'order_status', 'cost',
               'create_time', 'start_time', 'end_time'],
    'description': '服务工单表 (约30000条)',
}

SERVICE_EVALUATION = {
    'table': 'service_evaluation',
    'primary_key': 'eval_id',
    'fields': ['eval_id', 'order_id', 'elder_id', 'staff_id', 'service_type',
               'score', 'attitude_score', 'quality_score', 'timeliness_score',
               'eval_time'],
    'description': '服务评价表 (约20000条)',
}

HEALTH_RECORD = {
    'table': 'health_record',
    'primary_key': 'record_id',
    'fields': ['record_id', 'elder_id', 'chronic_disease', 'disability_type',
               'disability_level', 'blood_type', 'update_time'],
    'description': '健康档案表 (约5000条)',
}

HEALTH_MONITOR = {
    'table': 'health_monitor',
    'primary_key': 'monitor_id',
    'fields': ['monitor_id', 'elder_id', 'heart_rate', 'systolic_bp',
               'diastolic_bp', 'blood_sugar', 'body_temperature', 'spo2',
               'is_abnormal', 'monitor_time'],
    'description': '健康监测数据表 (约15000条)',
}

ACTIVITY_INFO = {
    'table': 'activity_info',
    'primary_key': 'activity_id',
    'fields': ['activity_id', 'community_id', 'activity_type', 'activity_name',
               'max_participants', 'activity_date', 'start_time', 'end_time', 'status'],
    'description': '活动信息表 (约100条)',
}

ACTIVITY_RECORD = {
    'table': 'activity_record',
    'primary_key': 'record_id',
    'fields': ['record_id', 'activity_id', 'elder_id', 'community_id',
               'sign_in_time', 'duration', 'rating'],
    'description': '活动参与记录表 (约8000条)',
}

ALERT_RECORD = {
    'table': 'alert_record',
    'primary_key': 'alert_id',
    'fields': ['alert_id', 'elder_id', 'community_id', 'alert_type',
               'alert_level', 'handle_status', 'alert_time', 'handle_time'],
    'description': '告警记录表 (约3000条)',
}

COST_RECORD = {
    'table': 'cost_record',
    'primary_key': 'cost_id',
    'fields': ['cost_id', 'order_id', 'elder_id', 'community_id', 'service_type',
               'total_cost', 'subsidy_amount', 'insurance_amount', 'self_pay_amount',
               'pay_method', 'pay_status', 'pay_time', 'create_time'],
    'description': '费用结算表 (约20000条)',
}

# ============================================================
# 所有表的清单
# ============================================================
ALL_TABLES = [
    COMMUNITY_INFO, ELDER_INFO, STAFF_INFO, SERVICE_ITEM,
    SERVICE_ORDER, SERVICE_EVALUATION, HEALTH_RECORD, HEALTH_MONITOR,
    ACTIVITY_INFO, ACTIVITY_RECORD, ALERT_RECORD, COST_RECORD,
]
