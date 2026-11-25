import jwt, datetime, functools
from flask import request
from config import Config
from utils.response import fail

def generate_token(user_id, username, role='user'):
    payload = {
        'user_id': user_id,
        'username': username,
        'role': role,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(days=7)
    }
    return jwt.encode(payload, Config.SECRET_KEY, algorithm='HS256')

def verify_token(token):
    try:
        return jwt.decode(token, Config.SECRET_KEY, algorithms=['HS256'])
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def login_required(f):
    @functools.wraps(f)
    def wrapper(*args, **kwargs):
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return fail('请先登录', 401)
        payload = verify_token(token)
        if not payload:
            return fail('登录已过期，请重新登录', 401)
        request.user = payload
        return f(*args, **kwargs)
    return wrapper
