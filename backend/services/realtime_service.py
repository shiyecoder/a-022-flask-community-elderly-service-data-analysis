"""
实时分析数据服务层
封装 R1~R6 实时分析数据的获取逻辑，优先从 Spark Streaming 结果表读取
"""
from utils.db import query, query_one


def _table_has_data(table_name):
    try:
        row = query_one(f"SELECT COUNT(*) as c FROM `{table_name}`")
        return row and row['c'] > 0
    except Exception:
        return False


def get_r1_order_status():
    """R1 实时工单状态"""
    if _table_has_data('spark_r1_order_status'):
        return query("""SELECT order_status as name, SUM(count) as value
                        FROM spark_r1_order_status
                        GROUP BY order_status
                        ORDER BY value DESC""")
    return query("SELECT order_status as name, COUNT(*) as value FROM service_order GROUP BY order_status")


def get_r2_alert_list():
    """R2 最近告警列表"""
    if _table_has_data('spark_r2_alert_list'):
        return query("SELECT elder_name, community_name, alert_type, alert_level, alert_time FROM spark_r2_alert_list ORDER BY alert_time DESC LIMIT 20")
    return query("""SELECT a.alert_type, a.alert_level, a.alert_time,
                    e.name as elder_name, c.community_name
                    FROM alert_record a LEFT JOIN elder_info e ON a.elder_id=e.elder_id
                    LEFT JOIN community_info c ON a.community_id=c.community_id
                    ORDER BY a.alert_time DESC LIMIT 20""")


def get_r3_community_heat():
    """R3 各社区服务热度"""
    if _table_has_data('spark_r3_community_heat'):
        return query("""SELECT community_name as name, SUM(order_count) as value
                        FROM spark_r3_community_heat
                        GROUP BY community_name
                        ORDER BY value DESC""")
    return query("""SELECT c.community_name as name, COUNT(o.order_id) as value
                    FROM community_info c LEFT JOIN service_order o ON c.community_id=o.community_id
                    AND o.create_time >= DATE_SUB(NOW(), INTERVAL 24 HOUR)
                    GROUP BY c.community_id, c.community_name ORDER BY value DESC""")


def get_r4_alert_level():
    """R4 告警级别分布"""
    if _table_has_data('spark_r4_alert_level'):
        return query("""SELECT alert_level as name, SUM(count) as value
                        FROM spark_r4_alert_level
                        GROUP BY alert_level
                        ORDER BY value DESC""")
    return query("SELECT alert_level as name, COUNT(*) as value FROM alert_record GROUP BY alert_level")


def get_r5_staff_workload():
    """R5 服务人员工作量排行"""
    if _table_has_data('spark_r5_staff_workload'):
        return query("SELECT staff_name as name, order_count, completed_count as completed FROM spark_r5_staff_workload ORDER BY order_count DESC LIMIT 10")
    return query("""SELECT s.name, COUNT(o.order_id) as order_count,
        SUM(CASE WHEN o.order_status IN ('已完成','已评价') THEN 1 ELSE 0 END) as completed
        FROM staff_info s LEFT JOIN service_order o ON s.staff_id=o.staff_id
        AND DATE(o.create_time) = CURDATE()
        GROUP BY s.staff_id, s.name ORDER BY order_count DESC LIMIT 10""")


def get_r6_service_dist():
    """R6 实时服务类型分布"""
    if _table_has_data('spark_r6_service_dist'):
        return query("""SELECT service_type as name, SUM(count) as value
                        FROM spark_r6_service_dist
                        GROUP BY service_type
                        ORDER BY value DESC""")
    rows = query("""SELECT service_type as name, COUNT(*) as value FROM service_order
                    WHERE create_time >= DATE_SUB(NOW(), INTERVAL 30 MINUTE)
                    GROUP BY service_type ORDER BY value DESC""")
    if not rows:
        rows = query("SELECT service_type as name, COUNT(*) as value FROM service_order GROUP BY service_type ORDER BY value DESC")
    return rows
