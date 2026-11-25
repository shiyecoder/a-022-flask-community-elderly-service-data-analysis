#!/bin/bash
# ============================================================
# 社区养老服务数据分析系统 — 项目部署脚本
#
# 前提: 已执行 install_env.sh 完成环境安装
# 使用: cd ~/elder_care_project && bash scripts/deploy_project.sh
# ============================================================

set -e

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

info()  { echo -e "${CYAN}[INFO] $1${NC}"; }
ok()    { echo -e "${GREEN}[OK]   $1${NC}"; }
warn()  { echo -e "${YELLOW}[WARN] $1${NC}"; }
fail()  { echo -e "${RED}[FAIL] $1${NC}"; exit 1; }

# 项目根目录
PROJECT_HOME=$(cd "$(dirname "$0")/.." && pwd)
echo ""
echo "=========================================================="
echo "  社区养老服务数据分析系统 — 项目部署"
echo "  项目目录: ${PROJECT_HOME}"
echo "=========================================================="
echo ""

# 加载环境变量
source /etc/profile.d/bigdata_env.sh 2>/dev/null || true

# ==========================================
# 1. 检查环境
# ==========================================
info "【1/7】 检查运行环境..."

java -version > /dev/null 2>&1 || fail "Java 未安装"
python3 --version > /dev/null 2>&1 || fail "Python3 未安装"
node --version > /dev/null 2>&1 || fail "Node.js 未安装"
ok "环境检查通过"

# ==========================================
# 2. 确保 MySQL 正在运行
# ==========================================
info "【2/7】 检查 MySQL..."

systemctl start mysqld 2>/dev/null || systemctl start mariadb 2>/dev/null || fail "MySQL 启动失败"
mysql -uroot -p123456 -e "SELECT 1" > /dev/null 2>&1 || fail "MySQL 连接失败 (密码应为 123456)"
ok "MySQL 运行正常"

# ==========================================
# 3. 初始化数据库
# ==========================================
info "【3/7】 初始化数据库..."

# 创建业务表
mysql -uroot -p123456 < ${PROJECT_HOME}/sql/create_tables.sql 2>/dev/null
ok "12 张业务表创建完成"

# 创建 Spark 结果表
mysql -uroot -p123456 < ${PROJECT_HOME}/sql/create_result_tables.sql 2>/dev/null
ok "Spark 分析结果表创建完成"

# ==========================================
# 4. 生成模拟数据 (约10万条)
# ==========================================
info "【4/7】 生成模拟数据 (约10万条, 耗时约30秒)..."

cd ${PROJECT_HOME}/data_generator
pip3 install pymysql faker werkzeug > /dev/null 2>&1
python3 generate_all.py

ok "模拟数据生成完成"

# ==========================================
# 5. 安装后端 Python 依赖
# ==========================================
info "【5/7】 安装后端 Python 依赖..."

cd ${PROJECT_HOME}/backend
pip3 install -r requirements.txt > /dev/null 2>&1

ok "后端依赖安装完成"

# ==========================================
# 6. 安装前端依赖 & 构建
# ==========================================
info "【6/7】 安装前端 npm 依赖 (首次可能需要 2-5 分钟)..."

cd ${PROJECT_HOME}/frontend
npm install > /dev/null 2>&1

ok "前端依赖安装完成"

# ==========================================
# 7. 给脚本添加执行权限
# ==========================================
info "【7/7】 设置脚本权限..."

chmod +x ${PROJECT_HOME}/scripts/*.sh
chmod +x ${PROJECT_HOME}/offline_analysis/run_all.sh 2>/dev/null || true
chmod +x ${PROJECT_HOME}/prediction_analysis/run_all.sh 2>/dev/null || true
chmod +x ${PROJECT_HOME}/realtime_analysis/start_streaming.sh 2>/dev/null || true

ok "权限设置完成"

# ==========================================
# 输出启动指引
# ==========================================
IP_ADDR=$(hostname -I | awk '{print $1}')

echo ""
echo "=========================================================="
echo -e "${GREEN}  项目部署完成!${NC}"
echo "=========================================================="
echo ""
echo "  -------- 启动后端 --------"
echo "  cd ${PROJECT_HOME}/backend"
echo "  nohup python3 app.py > /tmp/flask_backend.log 2>&1 &"
echo ""
echo "  -------- 启动前端 (开发模式) --------"
echo "  cd ${PROJECT_HOME}/frontend"
echo "  nohup npm run dev -- --host 0.0.0.0 > /tmp/frontend.log 2>&1 &"
echo ""
echo "  -------- 浏览器访问 --------"
echo "  http://${IP_ADDR}:8080"
echo "  登录账号: admin / admin123"
echo ""
echo "=========================================================="
echo "  -------- Spark 离线分析 (可选, 需要先启动 HDFS) --------"
echo "  source /etc/profile.d/bigdata_env.sh"
echo "  start-dfs.sh"
echo "  cd ${PROJECT_HOME}/offline_analysis && bash run_all.sh"
echo ""
echo "  -------- Spark 预测分析 (可选) --------"
echo "  cd ${PROJECT_HOME}/prediction_analysis && bash run_all.sh"
echo ""
echo "  -------- 实时分析 (可选, 需要先启动 Kafka) --------"
echo "  # 启动 Zookeeper"
echo "  \$KAFKA_HOME/bin/zookeeper-server-start.sh -daemon \$KAFKA_HOME/config/zookeeper.properties"
echo "  sleep 5"
echo "  # 启动 Kafka"
echo "  \$KAFKA_HOME/bin/kafka-server-start.sh -daemon \$KAFKA_HOME/config/server.properties"
echo "  sleep 3"
echo "  # 创建 Topics"
echo "  for t in service_order_topic health_monitor_topic alert_topic; do"
echo "    \$KAFKA_HOME/bin/kafka-topics.sh --create --topic \$t --bootstrap-server localhost:9092 --partitions 3 --replication-factor 1 --if-not-exists"
echo "  done"
echo "  # 启动 Spark Streaming"
echo "  cd ${PROJECT_HOME}/realtime_analysis && bash start_streaming.sh"
echo "  # 启动 Kafka 数据生产者"
echo "  cd ${PROJECT_HOME}/data_generator && nohup python3 realtime_producer.py > /tmp/kafka_producer.log 2>&1 &"
echo ""
echo "  -------- 一键启动所有服务 --------"
echo "  bash ${PROJECT_HOME}/scripts/start_all.sh"
echo ""
echo "  -------- 一键停止所有服务 --------"
echo "  bash ${PROJECT_HOME}/scripts/stop_all.sh"
echo ""
echo "=========================================================="
