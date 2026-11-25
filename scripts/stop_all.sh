#!/bin/bash
# ============================================================
# 社区养老服务数据分析系统 — 一键停止脚本
# 使用方法: bash stop_all.sh
# ============================================================

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo "=========================================="
echo "  社区养老服务数据分析系统 — 停止中..."
echo "=========================================="

# 1. 停止 Flask 后端
echo -e "${YELLOW}[1/6] 停止 Flask 后端...${NC}"
pkill -f "python3 app.py" 2>/dev/null
echo -e "${GREEN}  Flask 后端已停止${NC}"

# 2. 停止 Kafka 数据生产者
echo -e "${YELLOW}[2/6] 停止 Kafka 数据生产者...${NC}"
pkill -f "realtime_producer.py" 2>/dev/null
echo -e "${GREEN}  Kafka Producer 已停止${NC}"

# 3. 停止 Spark Streaming 任务
echo -e "${YELLOW}[3/6] 停止 Spark Streaming 任务...${NC}"
pkill -f "R1_realtime_order_monitor" 2>/dev/null
pkill -f "R2_health_alert" 2>/dev/null
pkill -f "spark-submit" 2>/dev/null
echo -e "${GREEN}  Spark Streaming 已停止${NC}"

# 4. 停止 Kafka
echo -e "${YELLOW}[4/6] 停止 Kafka...${NC}"
$KAFKA_HOME/bin/kafka-server-stop.sh 2>/dev/null
sleep 2
echo -e "${GREEN}  Kafka 已停止${NC}"

# 5. 停止 Zookeeper
echo -e "${YELLOW}[5/6] 停止 Zookeeper...${NC}"
$KAFKA_HOME/bin/zookeeper-server-stop.sh 2>/dev/null
sleep 2
echo -e "${GREEN}  Zookeeper 已停止${NC}"

# 6. 停止 HDFS
echo -e "${YELLOW}[6/6] 停止 HDFS...${NC}"
stop-dfs.sh 2>/dev/null
echo -e "${GREEN}  HDFS 已停止${NC}"

echo ""
echo "=========================================="
echo "  所有服务已停止!"
echo "=========================================="
echo "  如需停止 MySQL: sudo systemctl stop mysqld"
echo "=========================================="
