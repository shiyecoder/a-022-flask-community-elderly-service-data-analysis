"""
预测分析数据服务层
封装 P1~P4 预测分析数据的获取逻辑，优先从 Spark MLlib 结果表读取
"""
from utils.db import query, query_one


def _table_has_data(table_name):
    try:
        row = query_one(f"SELECT COUNT(*) as c FROM `{table_name}`")
        return row and row['c'] > 0
    except Exception:
        return False


def get_p1_demand():
    """P1 服务需求量预测"""
    if _table_has_data('spark_p1_demand_pred'):
        return query("SELECT month, actual_count, predicted_count, is_forecast FROM spark_p1_demand_pred ORDER BY month")
    return query("""SELECT DATE_FORMAT(create_time, '%%Y-%%m') as month, COUNT(*) as actual_count,
                    NULL as predicted_count, 0 as is_forecast
                    FROM service_order GROUP BY month ORDER BY month""")


def get_p2_health_risk():
    """P2 健康风险预测"""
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
        result['detail'] = query("SELECT elder_name, age, risk_score, risk_level FROM spark_p2_health_risk_detail ORDER BY risk_score DESC LIMIT 20")
    else:
        result['detail'] = []
    try:
        result['metrics'] = query("SELECT metric_name, metric_value FROM spark_model_metrics WHERE model_name='P2'")
    except Exception:
        result['metrics'] = []
    return result


def get_p3_satisfaction():
    """P3 满意度趋势预测"""
    if _table_has_data('spark_p3_satisfaction_pred'):
        return query("SELECT month, actual_score, predicted_score, is_forecast FROM spark_p3_satisfaction_pred ORDER BY month")
    return query("""SELECT DATE_FORMAT(eval_time, '%%Y-%%m') as month,
        ROUND(AVG(score),2) as actual_score, NULL as predicted_score, 0 as is_forecast
        FROM service_evaluation GROUP BY month ORDER BY month""")


def get_p4_peak_period():
    """P4 高峰时段预测"""
    if _table_has_data('spark_p4_peak_period'):
        return query("SELECT hour, actual_count, predicted_count, is_peak FROM spark_p4_peak_period ORDER BY hour")
    return query("""SELECT HOUR(create_time) as hour, COUNT(*) as actual_count,
                    NULL as predicted_count, 0 as is_peak
                    FROM service_order GROUP BY hour ORDER BY hour""")


def get_model_metrics():
    """获取所有模型评估指标"""
    try:
        return query("SELECT model_name, algorithm, metric_name, metric_value FROM spark_model_metrics ORDER BY model_name, metric_name")
    except Exception:
        return []
