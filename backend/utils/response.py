from flask import jsonify
import decimal, datetime, json

class CustomEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, decimal.Decimal):
            return float(obj)
        if isinstance(obj, (datetime.datetime, datetime.date)):
            return obj.strftime('%Y-%m-%d %H:%M:%S') if isinstance(obj, datetime.datetime) else obj.strftime('%Y-%m-%d')
        if isinstance(obj, datetime.time):
            return obj.strftime('%H:%M:%S')
        if isinstance(obj, datetime.timedelta):
            total_seconds = int(obj.total_seconds())
            hours, remainder = divmod(total_seconds, 3600)
            minutes, seconds = divmod(remainder, 60)
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        return super().default(obj)

def _default_serializer(obj):
    """通用 JSON 序列化（供 WebSocket 等非 Flask 场景使用）"""
    if isinstance(obj, decimal.Decimal):
        return float(obj)
    if isinstance(obj, (datetime.datetime, datetime.date)):
        return obj.strftime('%Y-%m-%d %H:%M:%S') if isinstance(obj, datetime.datetime) else obj.strftime('%Y-%m-%d')
    if isinstance(obj, datetime.time):
        return obj.strftime('%H:%M:%S')
    if isinstance(obj, datetime.timedelta):
        total_seconds = int(obj.total_seconds())
        hours, remainder = divmod(total_seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    return str(obj)

def success(data=None, msg='操作成功'):
    return json.dumps({'code': 200, 'msg': msg, 'data': data}, cls=CustomEncoder, ensure_ascii=False), 200, {'Content-Type': 'application/json'}

def fail(msg='操作失败', code=400):
    return jsonify({'code': code, 'msg': msg, 'data': None}), code

def page_response(page_data, msg='查询成功'):
    return json.dumps({'code': 200, 'msg': msg, 'data': page_data}, cls=CustomEncoder, ensure_ascii=False), 200, {'Content-Type': 'application/json'}
