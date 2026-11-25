from flask import Blueprint, request
from werkzeug.security import generate_password_hash, check_password_hash
from utils.db import query_one, execute
from utils.response import success, fail
from utils.auth import generate_token, login_required

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '')
    if not username or not password:
        return fail('用户名和密码不能为空')
    user = query_one("SELECT * FROM sys_user WHERE username=%s", (username,))
    if not user:
        return fail('用户不存在')
    if user['status'] == 0:
        return fail('账号已被禁用')
    if not check_password_hash(user['password'], password):
        return fail('密码错误')
    token = generate_token(user['id'], user['username'], user['role'])
    return success({
        'token': token,
        'user': {
            'id': user['id'],
            'username': user['username'],
            'nickname': user['nickname'],
            'avatar': user['avatar'],
            'role': user['role']
        }
    }, '登录成功')

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '')
    nickname = data.get('nickname', '').strip() or username
    if not username or not password:
        return fail('用户名和密码不能为空')
    if len(username) < 3 or len(username) > 20:
        return fail('用户名长度3-20位')
    if len(password) < 6:
        return fail('密码至少6位')
    existing = query_one("SELECT id FROM sys_user WHERE username=%s", (username,))
    if existing:
        return fail('用户名已存在')
    hashed = generate_password_hash(password)
    user_id = execute(
        "INSERT INTO sys_user (username, password, nickname, role) VALUES (%s, %s, %s, 'user')",
        (username, hashed, nickname)
    )
    token = generate_token(user_id, username, 'user')
    return success({
        'token': token,
        'user': {'id': user_id, 'username': username, 'nickname': nickname, 'avatar': '', 'role': 'user'}
    }, '注册成功')

@auth_bp.route('/profile', methods=['GET'])
@login_required
def profile():
    user = query_one("SELECT id, username, nickname, avatar, role, create_time FROM sys_user WHERE id=%s", (request.user['user_id'],))
    return success(user)

@auth_bp.route('/profile', methods=['PUT'])
@login_required
def update_profile():
    data = request.get_json()
    nickname = data.get('nickname', '').strip()
    avatar = data.get('avatar', '').strip()
    execute("UPDATE sys_user SET nickname=%s, avatar=%s WHERE id=%s", (nickname, avatar, request.user['user_id']))
    return success(msg='更新成功')

@auth_bp.route('/change-password', methods=['PUT'])
@login_required
def change_password():
    data = request.get_json()
    old_pwd = data.get('old_password', '')
    new_pwd = data.get('new_password', '')
    if len(new_pwd) < 6:
        return fail('新密码至少6位')
    user = query_one("SELECT password FROM sys_user WHERE id=%s", (request.user['user_id'],))
    if not check_password_hash(user['password'], old_pwd):
        return fail('原密码错误')
    execute("UPDATE sys_user SET password=%s WHERE id=%s", (generate_password_hash(new_pwd), request.user['user_id']))
    return success(msg='密码修改成功')
