"""
离线分析数据服务层
封装 L1~L9 离线分析数据的获取逻辑，优先从 Spark 结果表读取
"""
from utils.db import query, query_one


def _table_has_data(table_name):
    try:
        row = query_one(f"SELECT COUNT(*) as c FROM `{table_name}`")
        return row and row['c'] > 0
    except Exception:
        return False


def get_l1_community_elder():
    """L1 各社区老人数量分布"""
    if _table_has_data('spark_l1_community_elder'):
        return query("SELECT community_name as name, elder_count as value FROM spark_l1_community_elder ORDER BY elder_count DESC")
    return query("""SELECT c.community_name as name, COUNT(e.elder_id) as value
                    FROM community_info c LEFT JOIN elder_info e ON c.community_id=e.community_id
                    GROUP BY c.community_id, c.community_name ORDER BY value DESC""")


def get_l2_age_health():
    """L2 老人年龄段与健康分布"""
    if _table_has_data('spark_l2_age_health'):
        return query("SELECT age_group, health_level, count FROM spark_l2_age_health ORDER BY age_group, health_level")
    return query("""SELECT
        CASE WHEN age BETWEEN 60 AND 69 THEN '60-69岁'
             WHEN age BETWEEN 70 AND 79 THEN '70-79岁'
             WHEN age BETWEEN 80 AND 89 THEN '80-89岁'
             ELSE '90岁以上' END as age_group,
        health_level, COUNT(*) as count
        FROM elder_info GROUP BY age_group, health_level ORDER BY age_group""")


def get_l3_service_type():
    """L3 各类服务工单量统计"""
    if _table_has_data('spark_l3_service_type'):
        return query("SELECT service_type as name, order_count as value FROM spark_l3_service_type ORDER BY order_count DESC")
    return query("SELECT service_type as name, COUNT(*) as value FROM service_order GROUP BY service_type ORDER BY value DESC")


def get_l4_monthly_trend():
    """L4 月度工单趋势"""
    if _table_has_data('spark_l4_monthly_trend'):
        return query("SELECT month, service_type, order_count as count FROM spark_l4_monthly_trend ORDER BY month, service_type")
    return query("""SELECT DATE_FORMAT(create_time, '%%Y-%%m') as month, service_type, COUNT(*) as count
                    FROM service_order GROUP BY month, service_type ORDER BY month""")


def get_l5_satisfaction():
    """L5 服务满意度多维分析"""
    if _table_has_data('spark_l5_satisfaction'):
        return query("SELECT service_type, avg_score, avg_attitude, avg_quality, avg_timeliness FROM spark_l5_satisfaction ORDER BY service_type")
    return query("""SELECT service_type,
        ROUND(AVG(score),2) as avg_score, ROUND(AVG(attitude_score),2) as avg_attitude,
        ROUND(AVG(quality_score),2) as avg_quality, ROUND(AVG(timeliness_score),2) as avg_timeliness
        FROM service_evaluation GROUP BY service_type""")


def get_l6_activity():
    """L6 活动参与度分析"""
    if _table_has_data('spark_l6_activity'):
        return query("SELECT activity_type, participants, avg_duration, avg_rating FROM spark_l6_activity ORDER BY participants DESC")
    return query("""SELECT ai.activity_type, COUNT(ar.record_id) as participants,
        ROUND(AVG(ar.duration),1) as avg_duration, ROUND(AVG(ar.rating),2) as avg_rating
        FROM activity_record ar JOIN activity_info ai ON ar.activity_id=ai.activity_id
        GROUP BY ai.activity_type ORDER BY participants DESC""")


def get_l7_living_service():
    """L7 居住状态与服务需求关联"""
    if _table_has_data('spark_l7_living_service'):
        return query("SELECT living_status, service_type, order_count as count FROM spark_l7_living_service")
    return query("""SELECT e.living_status, o.service_type, COUNT(*) as count
                    FROM service_order o JOIN elder_info e ON o.elder_id=e.elder_id
                    GROUP BY e.living_status, o.service_type""")


def get_l8_cost():
    """L8 费用结算统计"""
    if _table_has_data('spark_l8_cost'):
        community_cost = query("""SELECT community_name, total_cost as total, subsidy_amount as subsidy,
                                  insurance_amount as insurance, self_pay_amount as self_pay
                                  FROM spark_l8_cost ORDER BY total_cost DESC""")
    else:
        community_cost = query("""SELECT c.community_name,
            ROUND(SUM(cr.total_cost),2) as total, ROUND(SUM(cr.subsidy_amount),2) as subsidy,
            ROUND(SUM(cr.insurance_amount),2) as insurance, ROUND(SUM(cr.self_pay_amount),2) as self_pay
            FROM cost_record cr JOIN community_info c ON cr.community_id=c.community_id
            GROUP BY c.community_id, c.community_name ORDER BY total DESC""")
    if _table_has_data('spark_l8_pay_method'):
        pay_methods = query("SELECT pay_method as name, count as value FROM spark_l8_pay_method ORDER BY count DESC")
    else:
        pay_methods = query("SELECT pay_method as name, COUNT(*) as value FROM cost_record GROUP BY pay_method")
    return {'community_cost': community_cost, 'pay_methods': pay_methods}


def get_l9_staff_performance():
    """L9 服务人员绩效排行"""
    if _table_has_data('spark_l9_staff_perf'):
        return query("""SELECT staff_name as name, service_category, skill_level,
                        order_count, completed_count as completed, avg_score
                        FROM spark_l9_staff_perf ORDER BY avg_score DESC, order_count DESC""")
    return query("""SELECT s.name, s.service_category, s.skill_level,
        COUNT(o.order_id) as order_count,
        SUM(CASE WHEN o.order_status='已完成' OR o.order_status='已评价' THEN 1 ELSE 0 END) as completed,
        ROUND(AVG(ev.score),2) as avg_score
        FROM staff_info s LEFT JOIN service_order o ON s.staff_id=o.staff_id
        LEFT JOIN service_evaluation ev ON s.staff_id=ev.staff_id
        GROUP BY s.staff_id, s.name, s.service_category, s.skill_level
        ORDER BY avg_score DESC, order_count DESC LIMIT 20""")
