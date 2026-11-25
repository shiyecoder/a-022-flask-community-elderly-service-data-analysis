"""
数据分析统计 API — 首页仪表盘 + 可视化大屏
优先从 Spark 分析结果表读取数据; 若结果表为空则回退到实时 SQL 查询
"""
from flask import Blueprint
from utils.db import query, query_one
from utils.response import success
from utils.auth import login_required

analysis_bp = Blueprint('analysis', __name__)


def _table_has_data(table_name):
    """检查 Spark 结果表是否有数据"""
    try:
        row = query_one(f"SELECT COUNT(*) as c FROM `{table_name}`")
        return row and row['c'] > 0
    except Exception:
        return False


# ============================================================
# 首页仪表盘概览（核心指标 + 6个图表数据）
# ============================================================
@analysis_bp.route('/overview', methods=['GET'])
@login_required
def overview():
    stats = {
        'elder_count': query_one("SELECT COUNT(*) as v FROM elder_info")['v'],
        'staff_count': query_one("SELECT COUNT(*) as v FROM staff_info")['v'],
        'order_count': query_one("SELECT COUNT(*) as v FROM service_order")['v'],
        'community_count': query_one("SELECT COUNT(*) as v FROM community_info")['v'],
        'alert_count': query_one("SELECT COUNT(*) as v FROM alert_record WHERE handle_status='待处理'")['v'],
        'avg_score': query_one("SELECT ROUND(AVG(score),1) as v FROM service_evaluation")['v'] or 0,
        'total_cost': query_one("SELECT ROUND(SUM(total_cost),2) as v FROM cost_record")['v'] or 0,
        'today_orders': query_one("SELECT COUNT(*) as v FROM service_order WHERE DATE(create_time)=CURDATE()")['v'],
    }
    return success(stats)


@analysis_bp.route('/dashboard/order-trend', methods=['GET'])
@login_required
def dashboard_order_trend():
    """图表1: 近12个月工单趋势"""
    rows = query("""SELECT DATE_FORMAT(create_time, '%%Y-%%m') as month, COUNT(*) as count
                    FROM service_order WHERE create_time >= DATE_SUB(NOW(), INTERVAL 12 MONTH)
                    GROUP BY month ORDER BY month""")
    return success(rows)


@analysis_bp.route('/dashboard/service-type-pie', methods=['GET'])
@login_required
def dashboard_service_type():
    """图表2: 服务类型分布饼图"""
    rows = query("SELECT service_type as name, COUNT(*) as value FROM service_order GROUP BY service_type ORDER BY value DESC")
    return success(rows)


@analysis_bp.route('/dashboard/community-elder', methods=['GET'])
@login_required
def dashboard_community_elder():
    """图表3: 各社区老人数量柱状图"""
    rows = query("""SELECT c.community_name as name, COUNT(e.elder_id) as value
                    FROM community_info c LEFT JOIN elder_info e ON c.community_id=e.community_id
                    GROUP BY c.community_id, c.community_name ORDER BY value DESC LIMIT 10""")
    return success(rows)


@analysis_bp.route('/dashboard/alert-level', methods=['GET'])
@login_required
def dashboard_alert_level():
    """图表4: 告警级别分布"""
    rows = query("SELECT alert_level as name, COUNT(*) as value FROM alert_record GROUP BY alert_level")
    return success(rows)


@analysis_bp.route('/dashboard/cost-monthly', methods=['GET'])
@login_required
def dashboard_cost_monthly():
    """图表5: 近12月费用趋势"""
    rows = query("""SELECT DATE_FORMAT(create_time, '%%Y-%%m') as month,
                    ROUND(SUM(total_cost),2) as total, ROUND(SUM(subsidy_amount),2) as subsidy,
                    ROUND(SUM(self_pay_amount),2) as self_pay
                    FROM cost_record WHERE create_time >= DATE_SUB(NOW(), INTERVAL 12 MONTH)
                    GROUP BY month ORDER BY month""")
    return success(rows)


@analysis_bp.route('/dashboard/order-status', methods=['GET'])
@login_required
def dashboard_order_status():
    """图表6: 工单状态分布"""
    rows = query("SELECT order_status as name, COUNT(*) as value FROM service_order GROUP BY order_status")
    return success(rows)


# ============================================================
# 大屏 — 综合概览（离线分析 L1~L9, 优先读 Spark 结果表）
# ============================================================
@analysis_bp.route('/screen/overview-stats', methods=['GET'])
@login_required
def screen_overview():
    stats = {
        'elder_count': query_one("SELECT COUNT(*) as v FROM elder_info")['v'],
        'order_count': query_one("SELECT COUNT(*) as v FROM service_order")['v'],
        'today_orders': query_one("SELECT COUNT(*) as v FROM service_order WHERE DATE(create_time)=CURDATE()")['v'],
        'avg_satisfaction': query_one("SELECT ROUND(AVG(score),2) as v FROM service_evaluation")['v'] or 0,
        'total_cost': query_one("SELECT ROUND(SUM(total_cost),2) as v FROM cost_record")['v'] or 0,
    }
    return success(stats)


@analysis_bp.route('/screen/L1', methods=['GET'])
@login_required
def screen_l1():
    """L1 各社区老人数量分布 — 优先读 Spark 结果"""
    if _table_has_data('spark_l1_community_elder'):
        rows = query("SELECT community_name as name, elder_count as value FROM spark_l1_community_elder ORDER BY elder_count DESC")
    else:
        rows = query("""SELECT c.community_name as name, COUNT(e.elder_id) as value
                        FROM community_info c LEFT JOIN elder_info e ON c.community_id=e.community_id
                        GROUP BY c.community_id, c.community_name ORDER BY value DESC""")
    return success(rows)


@analysis_bp.route('/screen/L2', methods=['GET'])
@login_required
def screen_l2():
    """L2 老人年龄段与健康分布 — 优先读 Spark 结果"""
    if _table_has_data('spark_l2_age_health'):
        rows = query("SELECT age_group, health_level, count FROM spark_l2_age_health ORDER BY age_group, health_level")
    else:
        rows = query("""SELECT
            CASE WHEN age BETWEEN 60 AND 69 THEN '60-69岁'
                 WHEN age BETWEEN 70 AND 79 THEN '70-79岁'
                 WHEN age BETWEEN 80 AND 89 THEN '80-89岁'
                 ELSE '90岁以上' END as age_group,
            health_level, COUNT(*) as count
            FROM elder_info GROUP BY age_group, health_level ORDER BY age_group""")
    return success(rows)


@analysis_bp.route('/screen/L3', methods=['GET'])
@login_required
def screen_l3():
    """L3 各类服务工单量统计 — 优先读 Spark 结果"""
    if _table_has_data('spark_l3_service_type'):
        rows = query("SELECT service_type as name, order_count as value FROM spark_l3_service_type ORDER BY order_count DESC")
    else:
        rows = query("SELECT service_type as name, COUNT(*) as value FROM service_order GROUP BY service_type ORDER BY value DESC")
    return success(rows)


@analysis_bp.route('/screen/L4', methods=['GET'])
@login_required
def screen_l4():
    """L4 月度工单趋势 — 优先读 Spark 结果"""
    if _table_has_data('spark_l4_monthly_trend'):
        rows = query("SELECT month, service_type, order_count as count FROM spark_l4_monthly_trend ORDER BY month, service_type")
    else:
        rows = query("""SELECT DATE_FORMAT(create_time, '%%Y-%%m') as month, service_type, COUNT(*) as count
                        FROM service_order GROUP BY month, service_type ORDER BY month""")
    return success(rows)


@analysis_bp.route('/screen/L5', methods=['GET'])
@login_required
def screen_l5():
    """L5 服务满意度多维分析 — 优先读 Spark 结果"""
    if _table_has_data('spark_l5_satisfaction'):
        rows = query("""SELECT service_type, avg_score, avg_attitude, avg_quality, avg_timeliness
                        FROM spark_l5_satisfaction ORDER BY service_type""")
    else:
        rows = query("""SELECT service_type,
            ROUND(AVG(score),2) as avg_score, ROUND(AVG(attitude_score),2) as avg_attitude,
            ROUND(AVG(quality_score),2) as avg_quality, ROUND(AVG(timeliness_score),2) as avg_timeliness
            FROM service_evaluation GROUP BY service_type""")
    return success(rows)


@analysis_bp.route('/screen/L6', methods=['GET'])
@login_required
def screen_l6():
    """L6 活动参与度分析 — 优先读 Spark 结果"""
    if _table_has_data('spark_l6_activity'):
        rows = query("SELECT activity_type, participants, avg_duration, avg_rating FROM spark_l6_activity ORDER BY participants DESC")
    else:
        rows = query("""SELECT ai.activity_type, COUNT(ar.record_id) as participants,
            ROUND(AVG(ar.duration),1) as avg_duration, ROUND(AVG(ar.rating),2) as avg_rating
            FROM activity_record ar JOIN activity_info ai ON ar.activity_id=ai.activity_id
            GROUP BY ai.activity_type ORDER BY participants DESC""")
    return success(rows)


@analysis_bp.route('/screen/L7', methods=['GET'])
@login_required
def screen_l7():
    """L7 居住状态与服务需求关联 — 优先读 Spark 结果"""
    if _table_has_data('spark_l7_living_service'):
        rows = query("SELECT living_status, service_type, order_count as count FROM spark_l7_living_service")
    else:
        rows = query("""SELECT e.living_status, o.service_type, COUNT(*) as count
                        FROM service_order o JOIN elder_info e ON o.elder_id=e.elder_id
                        GROUP BY e.living_status, o.service_type""")
    return success(rows)


@analysis_bp.route('/screen/L8', methods=['GET'])
@login_required
def screen_l8():
    """L8 费用结算统计 — 优先读 Spark 结果"""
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

    return success({'community_cost': community_cost, 'pay_methods': pay_methods})


@analysis_bp.route('/screen/L9', methods=['GET'])
@login_required
def screen_l9():
    """L9 服务人员绩效排行 — 优先读 Spark 结果"""
    if _table_has_data('spark_l9_staff_perf'):
        rows = query("""SELECT staff_name as name, service_category, skill_level,
                        order_count, completed_count as completed, avg_score
                        FROM spark_l9_staff_perf ORDER BY avg_score DESC, order_count DESC""")
    else:
        rows = query("""SELECT s.name, s.service_category, s.skill_level,
            COUNT(o.order_id) as order_count,
            SUM(CASE WHEN o.order_status='已完成' OR o.order_status='已评价' THEN 1 ELSE 0 END) as completed,
            ROUND(AVG(ev.score),2) as avg_score
            FROM staff_info s
            LEFT JOIN service_order o ON s.staff_id=o.staff_id
            LEFT JOIN service_evaluation ev ON s.staff_id=ev.staff_id
            GROUP BY s.staff_id, s.name, s.service_category, s.skill_level
            ORDER BY avg_score DESC, order_count DESC LIMIT 20""")
    return success(rows)


# ============================================================
# 大屏 — 实时监控 (R1~R6, 优先读 Spark Streaming 结果表)
# ============================================================
@analysis_bp.route('/screen/R1', methods=['GET'])
@login_required
def screen_r1():
    """R1 实时工单状态 — 优先读 Spark Streaming 结果"""
    if _table_has_data('spark_r1_order_status'):
        rows = query("""SELECT order_status as name, SUM(count) as value
                        FROM spark_r1_order_status
                        GROUP BY order_status
                        ORDER BY value DESC""")
    else:
        rows = query("SELECT order_status as name, COUNT(*) as value FROM service_order GROUP BY order_status")
    return success(rows)


@analysis_bp.route('/screen/R2', methods=['GET'])
@login_required
def screen_r2():
    """R2 最近告警列表 — 优先读 Spark Streaming 结果"""
    if _table_has_data('spark_r2_alert_list'):
        rows = query("""SELECT elder_name, community_name, alert_type, alert_level, alert_time
                        FROM spark_r2_alert_list ORDER BY alert_time DESC LIMIT 20""")
    else:
        rows = query("""SELECT a.alert_type, a.alert_level, a.alert_time,
                        e.name as elder_name, c.community_name
                        FROM alert_record a
                        LEFT JOIN elder_info e ON a.elder_id=e.elder_id
                        LEFT JOIN community_info c ON a.community_id=c.community_id
                        ORDER BY a.alert_time DESC LIMIT 20""")
    return success(rows)


@analysis_bp.route('/screen/R3', methods=['GET'])
@login_required
def screen_r3():
    """R3 各社区服务热度 — 优先读 Spark Streaming 结果"""
    if _table_has_data('spark_r3_community_heat'):
        rows = query("""SELECT community_name as name, SUM(order_count) as value
                        FROM spark_r3_community_heat
                        GROUP BY community_name
                        ORDER BY value DESC""")
    else:
        rows = query("""SELECT c.community_name as name, COUNT(o.order_id) as value
                        FROM community_info c LEFT JOIN service_order o ON c.community_id=o.community_id
                        AND o.create_time >= DATE_SUB(NOW(), INTERVAL 24 HOUR)
                        GROUP BY c.community_id, c.community_name ORDER BY value DESC""")
    return success(rows)


@analysis_bp.route('/screen/R4', methods=['GET'])
@login_required
def screen_r4():
    """R4 告警级别分布 — 优先读 Spark Streaming 结果"""
    if _table_has_data('spark_r4_alert_level'):
        rows = query("""SELECT alert_level as name, SUM(count) as value
                        FROM spark_r4_alert_level
                        GROUP BY alert_level
                        ORDER BY value DESC""")
    else:
        rows = query("SELECT alert_level as name, COUNT(*) as value FROM alert_record GROUP BY alert_level")
    return success(rows)


@analysis_bp.route('/screen/R5', methods=['GET'])
@login_required
def screen_r5():
    """R5 服务人员工作量排行 — 优先读 Spark Streaming 结果"""
    if _table_has_data('spark_r5_staff_workload'):
        rows = query("""SELECT staff_name as name, order_count, completed_count as completed
                        FROM spark_r5_staff_workload ORDER BY order_count DESC LIMIT 10""")
    else:
        rows = query("""SELECT s.name, COUNT(o.order_id) as order_count,
            SUM(CASE WHEN o.order_status IN ('已完成','已评价') THEN 1 ELSE 0 END) as completed
            FROM staff_info s LEFT JOIN service_order o ON s.staff_id=o.staff_id
            AND DATE(o.create_time) = CURDATE()
            GROUP BY s.staff_id, s.name ORDER BY order_count DESC LIMIT 10""")
    return success(rows)


@analysis_bp.route('/screen/R6', methods=['GET'])
@login_required
def screen_r6():
    """R6 实时服务类型分布 — 优先读 Spark Streaming 结果"""
    if _table_has_data('spark_r6_service_dist'):
        rows = query("""SELECT service_type as name, SUM(count) as value
                        FROM spark_r6_service_dist
                        GROUP BY service_type
                        ORDER BY value DESC""")
    else:
        rows = query("""SELECT service_type as name, COUNT(*) as value FROM service_order
                        WHERE create_time >= DATE_SUB(NOW(), INTERVAL 30 MINUTE)
                        GROUP BY service_type ORDER BY value DESC""")
        if not rows:
            rows = query("SELECT service_type as name, COUNT(*) as value FROM service_order GROUP BY service_type ORDER BY value DESC")
    return success(rows)


# ============================================================
# 大屏 — 预测分析 (P1~P4, 优先读 Spark MLlib 结果表)
# ============================================================
@analysis_bp.route('/screen/P1', methods=['GET'])
@login_required
def screen_p1():
    """P1 服务需求量预测 — 优先读 Spark MLlib 结果"""
    if _table_has_data('spark_p1_demand_pred'):
        rows = query("""SELECT month, actual_count, predicted_count, is_forecast
                        FROM spark_p1_demand_pred ORDER BY month""")
    else:
        rows = query("""SELECT DATE_FORMAT(create_time, '%%Y-%%m') as month, COUNT(*) as actual_count,
                        NULL as predicted_count, 0 as is_forecast
                        FROM service_order GROUP BY month ORDER BY month""")
    return success(rows)


@analysis_bp.route('/screen/P2', methods=['GET'])
@login_required
def screen_p2():
    """P2 健康风险预测 — 优先读 Spark MLlib 结果"""
    result = {}
    if _table_has_data('spark_p2_health_risk'):
        result['summary'] = query("SELECT risk_level, count FROM spark_p2_health_risk")
    else:
        result['summary'] = query("""SELECT
            CASE WHEN h.chronic_disease='无' AND m.abnormal_rate < 0.1 THEN '低风险'
                 WHEN h.chronic_disease!='无' AND m.abnormal_rate < 0.3 THEN '中风险'
                 ELSE '高风险' END as risk_level, COUNT(*) as count
            FROM health_record h
            LEFT JOIN (SELECT elder_id, AVG(is_abnormal) as abnormal_rate FROM health_monitor GROUP BY elder_id) m
            ON h.elder_id=m.elder_id GROUP BY risk_level""")

    if _table_has_data('spark_p2_health_risk_detail'):
        result['detail'] = query("""SELECT elder_name, age, risk_score, risk_level
                                    FROM spark_p2_health_risk_detail ORDER BY risk_score DESC LIMIT 20""")
    else:
        result['detail'] = []

    # 模型评估指标
    try:
        result['metrics'] = query("SELECT metric_name, metric_value FROM spark_model_metrics WHERE model_name='P2'")
    except Exception:
        result['metrics'] = []

    return success(result)


@analysis_bp.route('/screen/P3', methods=['GET'])
@login_required
def screen_p3():
    """P3 满意度趋势预测 — 优先读 Spark MLlib 结果"""
    if _table_has_data('spark_p3_satisfaction_pred'):
        rows = query("""SELECT month, actual_score, predicted_score, is_forecast
                        FROM spark_p3_satisfaction_pred ORDER BY month""")
    else:
        rows = query("""SELECT DATE_FORMAT(eval_time, '%%Y-%%m') as month,
            ROUND(AVG(score),2) as actual_score, NULL as predicted_score, 0 as is_forecast
            FROM service_evaluation GROUP BY month ORDER BY month""")
    return success(rows)


@analysis_bp.route('/screen/P4', methods=['GET'])
@login_required
def screen_p4():
    """P4 高峰时段预测 — 优先读 Spark MLlib 结果"""
    if _table_has_data('spark_p4_peak_period'):
        rows = query("""SELECT hour, actual_count, predicted_count, is_peak
                        FROM spark_p4_peak_period ORDER BY hour""")
    else:
        rows = query("""SELECT HOUR(create_time) as hour, COUNT(*) as actual_count,
                        NULL as predicted_count, 0 as is_peak
                        FROM service_order GROUP BY hour ORDER BY hour""")
    return success(rows)


# ============================================================
# 模型评估指标接口
# ============================================================
@analysis_bp.route('/screen/model-metrics', methods=['GET'])
@login_required
def screen_model_metrics():
    """获取所有模型的评估指标"""
    try:
        rows = query("SELECT model_name, algorithm, metric_name, metric_value FROM spark_model_metrics ORDER BY model_name, metric_name")
    except Exception:
        rows = []
    return success(rows)
