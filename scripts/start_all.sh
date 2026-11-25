#!/bin/bash
# ============================================================
# 社区养老服务数据分析系统 — 一键启动脚本
# 使用方法: bash start_all.sh
# ============================================================

# 项目根目录（根据实际部署路径修改）
PROJECT_HOME=~/elder_care_project

# 颜色输出
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # 无色

echo "=========================================="
echo "  社区养老服务数据分析系统 — 启动中..."
echo "=========================================="

# ------------------------------------------
# 1. 启动 MySQL
# ------------------------------------------
echo -e "${YELLOW}[1/8] 启动 MySQL ...${NC}"
sudo systemctl start mysqld
if systemctl is-active --quiet mysqld; then
    echo -e "${GREEN}  MySQL 启动成功${NC}"
else
    echo -e "${RED}  MySQL 启动失败，请检查${NC}"
    exit 1
fi

# ------------------------------------------
# 2. 启动 HDFS
# ------------------------------------------
echo -e "${YELLOW}[2/8] 启动 Hadoop HDFS ...${NC}"
start-dfs.sh
sleep 3
if jps | grep -q "NameNode"; then
    echo -e "${GREEN}  HDFS 启动成功（NameNode 已运行）${NC}"
else
    echo -e "${RED}  HDFS 启动失败，请检查${NC}"
    exit 1
fi

# ------------------------------------------
# 3. 启动 Zookeeper + Kafka
# ------------------------------------------
echo -e "${YELLOW}[3/8] 启动 Zookeeper ...${NC}"
$KAFKA_HOME/bin/zookeeper-server-start.sh -daemon $KAFKA_HOME/config/zookeeper.properties
sleep 5
if jps | grep -q "QuorumPeerMain"; then
    echo -e "${GREEN}  Zookeeper 启动成功${NC}"
else
    echo -e "${RED}  Zookeeper 启动失败，请检查${NC}"
    exit 1
fi

echo -e "${YELLOW}[4/8] 启动 Kafka ...${NC}"
$KAFKA_HOME/bin/kafka-server-start.sh -daemon $KAFKA_HOME/config/server.properties
sleep 3
if jps | grep -q "Kafka"; then
    echo -e "${GREEN}  Kafka 启动成功${NC}"
else
    echo -e "${RED}  Kafka 启动失败，请检查${NC}"
    exit 1
fi

# ------------------------------------------
# 4. 创建 Kafka Topics（如果不存在）
# ------------------------------------------
echo -e "${YELLOW}[5/8] 创建 Kafka Topics ...${NC}"
for TOPIC in service_order_topic health_monitor_topic alert_topic; do
    $KAFKA_HOME/bin/kafka-topics.sh --create --topic $TOPIC \
        --bootstrap-server localhost:9092 \
        --partitions 3 --replication-factor 1 \
        --if-not-exists 2>/dev/null
    echo -e "${GREEN}  Topic: $TOPIC 就绪${NC}"
done

# ------------------------------------------
# 5. 启动 Spark Streaming 实时分析任务
# ------------------------------------------
echo -e "${YELLOW}[6/8] 启动 Spark Streaming 实时分析 ...${NC}"
cd $PROJECT_HOME/realtime_analysis
bash start_streaming.sh
sleep 2
echo -e "${GREEN}  Spark Streaming 已在后台启动${NC}"

# ------------------------------------------
# 6. 启动 Kafka 实时数据生产者
# ------------------------------------------
echo -e "${YELLOW}[7/8] 启动 Kafka 实时数据生产者 ...${NC}"
cd $PROJECT_HOME/data_generator
nohup python3 realtime_producer.py > /tmp/kafka_producer.log 2>&1 &
sleep 1
echo -e "${GREEN}  Kafka Producer 已在后台启动（日志: /tmp/kafka_producer.log）${NC}"

# ------------------------------------------
# 7. 启动 Flask 后端
# ------------------------------------------
echo -e "${YELLOW}[8/8] 启动 Flask 后端 ...${NC}"
cd $PROJECT_HOME/backend
nohup python3 app.py > /tmp/flask_backend.log 2>&1 &
sleep 2
if ss -tlnp | grep -q ":5000"; then
    echo -e "${GREEN}  Flask 后端启动成功（端口 5000）${NC}"
else
    echo -e "${YELLOW}  Flask 后端正在启动中，请稍后检查端口 5000${NC}"
fi

# ------------------------------------------
# 输出汇总
# ------------------------------------------
echo ""
echo "=========================================="
echo "  所有后端服务已启动完成!"
echo "=========================================="
echo ""
echo "  接下来请手动启动前端（需要在前台运行以便查看）:"
echo ""
echo "    cd $PROJECT_HOME/frontend"
echo "    npm run dev -- --host 0.0.0.0"
echo ""
echo "  然后在 Windows 浏览器访问:"
echo "    http://$(hostname -I | awk '{print $1}'):8080"
echo ""
echo "=========================================="
echo "  日志文件位置:"
echo "    Spark Streaming R1: /tmp/spark_r1_streaming.log"
echo "    Spark Streaming R2: /tmp/spark_r2_streaming.log"
echo "    Kafka Producer    : /tmp/kafka_producer.log"
echo "    Flask Backend     : /tmp/flask_backend.log"
echo "=========================================="
echo ""
echo "  离线分析（需手动执行一次）:"
echo "    cd $PROJECT_HOME/offline_analysis && bash run_all.sh"
echo ""
echo "  预测分析（需手动执行一次）:"
echo "    cd $PROJECT_HOME/prediction_analysis && bash run_all.sh"
echo ""
echo "  查看 Java 进程: jps"
echo "  停止所有服务:   bash $(dirname $0)/stop_all.sh"
echo "=========================================="
