from flask import Flask
from flask_cors import CORS
from config import Config
from api.auth_api import auth_bp
from api.upload_api import upload_bp
from api.crud import crud_bp
from api.analysis_api import analysis_bp
import os

app = Flask(__name__)
app.config.from_object(Config)
CORS(app, supports_credentials=True)

os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)

# 注册蓝图
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(upload_bp, url_prefix='/api')
app.register_blueprint(crud_bp, url_prefix='/api')
app.register_blueprint(analysis_bp, url_prefix='/api')

# 初始化 WebSocket 实时推送
from websocket.ws_handler import init_websocket
init_websocket(app)

@app.route('/')
def index():
    return {'msg': '社区养老服务数据分析系统 API 运行中'}

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', '0') == '1'
    app.run(host='0.0.0.0', port=port, debug=debug)
