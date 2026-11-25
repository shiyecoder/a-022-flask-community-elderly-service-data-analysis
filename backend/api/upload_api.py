import os, uuid
from flask import Blueprint, request, send_from_directory
from config import Config
from utils.response import success, fail
from utils.auth import login_required

upload_bp = Blueprint('upload', __name__)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

@upload_bp.route('/upload', methods=['POST'])
@login_required
def upload_file():
    if 'file' not in request.files:
        return fail('未选择文件')
    f = request.files['file']
    if f.filename == '':
        return fail('未选择文件')
    if not allowed_file(f.filename):
        return fail('不支持的文件格式')
    ext = f.filename.rsplit('.', 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
    f.save(os.path.join(Config.UPLOAD_FOLDER, filename))
    url = f"/api/uploads/{filename}"
    return success({'url': url, 'filename': filename}, '上传成功')

@upload_bp.route('/uploads/<path:filename>', methods=['GET'])
def get_file(filename):
    return send_from_directory(Config.UPLOAD_FOLDER, filename)
