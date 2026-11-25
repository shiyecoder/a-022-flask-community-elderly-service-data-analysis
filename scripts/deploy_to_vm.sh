#!/bin/bash
# ============================================================
# 在虚拟机上执行 — 初始化数据库 + 部署 Spark/Kafka 脚本
#
# 使用方式:
#   1. 先在 Windows 用 scp 把项目上传到虚拟机
#   2. ssh 到虚拟机执行此脚本
#
#   cd ~/elder_care_project && bash scripts/deploy_to_vm.sh
# ============================================================

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

info()  { echo -e "${CYAN}[INFO] $1${NC}"; }
ok()    { echo -e "${GREEN}[OK]   $1${NC}"; }

PROJECT_HOME=$(cd "$(dirname "$0")/.." && pwd)

echo ""
echo "=========================================================="
echo "  虚拟机端部署 — 数据库初始化 + Spark 脚本准备"
echo "  项目目录: ${PROJECT_HOME}"
echo "=========================================================="
echo ""

source /etc/profile.d/bigdata_env.sh 2>/dev/null || true

# ========== 1. 初始化数据库 ==========
info "【1/4】初始化 MySQL 数据库..."

mysql -uroot -p123456 < ${PROJECT_HOME}/sql/create_tables.sql 2>/dev/null
ok "12 张业务表创建完成"

mysql -uroot -p123456 < ${PROJECT_HOME}/sql/create_result_tables.sql 2>/dev/null
ok "Spark 结果表创建完成"

# ========== 2. 给脚本加执行权限 ==========
info "【2/4】设置脚本权限..."

chmod +x ${PROJECT_HOME}/scripts/*.sh 2>/dev/null || true
chmod +x ${PROJECT_HOME}/offline_analysis/run_all.sh 2>/dev/null || true
chmod +x ${PROJECT_HOME}/prediction_analysis/run_all.sh 2>/dev/null || true
chmod +x ${PROJECT_HOME}/realtime_analysis/start_streaming.sh 2>/dev/null || true

ok "权限设置完成"

# ========== 3. 安装 Python 依赖 (生成数据用) ==========
info "【3/4】安装 Python 依赖..."

pip3 install pymysql faker werkzeug > /dev/null 2>&1

ok "Python 依赖就绪"

# ========== 4. 生成模拟数据 ==========
info "【4/4】生成模拟数据 (约10万条, 需要约30秒)..."

cd ${PROJECT_HOME}/data_generator

# 虚拟机上生成数据要连 localhost
python3 -c "
import generate_all
generate_all.DB_CONFIG['host'] = '127.0.0.1'
conn = generate_all.get_conn()
try:
    generate_all.gen_community(conn)
    generate_all.gen_staff(conn)
    generate_all.gen_elder(conn)
    generate_all.gen_health_record(conn)
    generate_all.gen_service_item(conn)
    generate_all.gen_service_order(conn)
    generate_all.gen_evaluation(conn)
    generate_all.gen_health_monitor(conn)
    generate_all.gen_activity_info(conn)
    generate_all.gen_activity_record(conn)
    generate_all.gen_alert(conn)
    generate_all.gen_cost(conn)
    generate_all.fix_admin_password(conn)
    # 统计
    tables = ['community_info','elder_info','staff_info','service_item','service_order',
              'service_evaluation','health_record','health_monitor','activity_info',
              'activity_record','alert_record','cost_record']
    total = 0
    cur = conn.cursor()
    print()
    print('数据量汇总:')
    for t in tables:
        cur.execute(f'SELECT COUNT(*) FROM {t}')
        cnt = cur.fetchone()[0]
        total += cnt
        print(f'  {t}: {cnt:,} 条')
    print(f'总计: {total:,} 条')
finally:
    conn.close()
"

ok "模拟数据生成完成"

# ========== 汇总 ==========
LOCAL_IP=$(hostname -I | awk '{print $1}')

echo ""
echo "=========================================================="
echo -e "${GREEN}  虚拟机端部署完成!${NC}"
echo "=========================================================="
echo ""
echo "  数据库: elder_care (12张业务表 + Spark结果表)"
echo "  数据量: 约10万条"
echo ""
echo "  -------- 启动大数据服务 --------"
echo ""
echo "  # 1. 启动 HDFS"
echo "  start-dfs.sh"
echo ""
echo "  # 2. 启动 Zookeeper + Kafka"
echo "  \$KAFKA_HOME/bin/zookeeper-server-start.sh -daemon \$KAFKA_HOME/config/zookeeper.properties"
echo "  sleep 5"
echo "  \$KAFKA_HOME/bin/kafka-server-start.sh -daemon \$KAFKA_HOME/config/server.properties"
echo "  sleep 3"
echo ""
echo "  # 3. 创建 Kafka Topics"
echo "  for t in service_order_topic health_monitor_topic alert_topic; do"
echo "    \$KAFKA_HOME/bin/kafka-topics.sh --create --topic \$t --bootstrap-server localhost:9092 --partitions 3 --replication-factor 1 --if-not-exists"
echo "  done"
echo ""
echo "  # 4. 运行离线分析"
echo "  cd ${PROJECT_HOME}/offline_analysis && bash run_all.sh"
echo ""
echo "  # 5. 运行预测分析"
echo "  cd ${PROJECT_HOME}/prediction_analysis && bash run_all.sh"
echo ""
echo "  # 6. 启动实时流处理"
echo "  cd ${PROJECT_HOME}/realtime_analysis && bash start_streaming.sh"
echo ""
echo "  -------- Windows 端 --------"
echo ""
echo "  Windows 项目已配置连接 ${LOCAL_IP}:3306 (MySQL)"
echo "  和 ${LOCAL_IP}:9092 (Kafka)"
echo ""
echo "  在 Windows 上执行:"
echo "  cd backend && python app.py          # 启动后端"
echo "  cd frontend && npm run dev           # 启动前端"
echo "  浏览器打开 http://localhost:8080"
echo ""
echo "=========================================================="
