"""
WebSocket 推送处理模块
基于 flask-sock 实现实时数据推送，供实时监控大屏使用
"""
import json
import time
import threading
from flask import Blueprint
from utils.db import query
from utils.response import _default_serializer

ws_bp = Blueprint('websocket', __name__)

# 存储活跃的 WebSocket 连接
_active_connections = []
_lock = threading.Lock()


def _json_dumps(obj):
    """安全的 JSON 序列化"""
    return json.dumps(obj, ensure_ascii=False, default=_default_serializer)


def _fetch_realtime_data():
    """获取实时监控数据（R1~R6），供 WebSocket 推送"""
    try:
        # R1 工单状态
        r1 = query("SELECT order_status as name, COUNT(*) as value FROM service_order GROUP BY order_status")
        # R2 最近告警
        r2 = query("""SELECT a.alert_type, a.alert_level, a.alert_time,
                       e.name as elder_name, c.community_name
                       FROM alert_record a
                       LEFT JOIN elder_info e ON a.elder_id=e.elder_id
                       LEFT JOIN community_info c ON a.community_id=c.community_id
                       ORDER BY a.alert_time DESC LIMIT 15""")
        # R3 社区热度
        r3 = query("""SELECT c.community_name as name, COUNT(o.order_id) as value
                       FROM community_info c LEFT JOIN service_order o ON c.community_id=o.community_id
                       AND o.create_time >= DATE_SUB(NOW(), INTERVAL 24 HOUR)
                       GROUP BY c.community_id, c.community_name ORDER BY value DESC""")
        # R4 告警级别
        r4 = query("SELECT alert_level as name, COUNT(*) as value FROM alert_record GROUP BY alert_level")
        # R5 人员工作量
        r5 = query("""SELECT s.name, COUNT(o.order_id) as order_count,
                       SUM(CASE WHEN o.order_status IN ('已完成','已评价') THEN 1 ELSE 0 END) as completed
                       FROM staff_info s LEFT JOIN service_order o ON s.staff_id=o.staff_id
                       AND DATE(o.create_time) = CURDATE()
                       GROUP BY s.staff_id, s.name ORDER BY order_count DESC LIMIT 10""")
        # R6 服务类型分布
        r6 = query("""SELECT service_type as name, COUNT(*) as value FROM service_order
                       GROUP BY service_type ORDER BY value DESC""")

        # 尝试从 Spark 结果表读取（如果有数据）
        try:
            spark_r1 = query("""SELECT order_status as name, SUM(count) as value
                                FROM spark_r1_order_status
                                GROUP BY order_status
                                ORDER BY value DESC""")
            if spark_r1:
                r1 = spark_r1
        except Exception:
            pass
        try:
            spark_r2 = query("SELECT elder_name, community_name, alert_type, alert_level, alert_time FROM spark_r2_alert_list ORDER BY alert_time DESC LIMIT 15")
            if spark_r2:
                r2 = spark_r2
        except Exception:
            pass
        try:
            spark_r3 = query("""SELECT community_name as name, SUM(order_count) as value
                                FROM spark_r3_community_heat
                                GROUP BY community_name
                                ORDER BY value DESC""")
            if spark_r3:
                r3 = spark_r3
        except Exception:
            pass
        try:
            spark_r4 = query("""SELECT alert_level as name, SUM(count) as value
                                FROM spark_r4_alert_level
                                GROUP BY alert_level
                                ORDER BY value DESC""")
            if spark_r4:
                r4 = spark_r4
        except Exception:
            pass
        try:
            spark_r5 = query("SELECT staff_name as name, order_count, completed_count as completed FROM spark_r5_staff_workload ORDER BY order_count DESC LIMIT 10")
            if spark_r5:
                r5 = spark_r5
        except Exception:
            pass
        try:
            spark_r6 = query("""SELECT service_type as name, SUM(count) as value
                                FROM spark_r6_service_dist
                                GROUP BY service_type
                                ORDER BY value DESC""")
            if spark_r6:
                r6 = spark_r6
        except Exception:
            pass

        return {
            'R1': r1, 'R2': r2, 'R3': r3,
            'R4': r4, 'R5': r5, 'R6': r6,
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
        }
    except Exception as e:
        return {'error': str(e)}


def init_websocket(app):
    """
    初始化 WebSocket，使用 flask-sock
    """
    try:
        from flask_sock import Sock
    except ImportError:
        print("[WebSocket] flask-sock 未安装，WebSocket 功能不可用")
        print("[WebSocket] 请执行: pip install flask-sock")
        return

    sock = Sock(app)

    @sock.route('/ws/realtime')
    def realtime_ws(ws):
        """实时数据推送 WebSocket 端点"""
        with _lock:
            _active_connections.append(ws)
        print(f"[WebSocket] 新连接, 当前连接数: {len(_active_connections)}")

        try:
            while True:
                # 获取实时数据
                data = _fetch_realtime_data()
                ws.send(_json_dumps(data))
                # 每 5 秒推送一次
                time.sleep(5)
        except Exception:
            pass
        finally:
            with _lock:
                if ws in _active_connections:
                    _active_connections.remove(ws)
            print(f"[WebSocket] 连接断开, 当前连接数: {len(_active_connections)}")

    print("[WebSocket] 实时推送已启用, 端点: /ws/realtime")
