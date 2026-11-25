#!/bin/bash
# ============================================================
# Spark Streaming 实时分析启动脚本
# 启动两个 Streaming 任务:
#   R1: 实时工单监控 (含 R3/R5/R6)
#   R2: 实时健康告警 (含 R4)
# ============================================================

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
MYSQL_JAR="${SPARK_HOME}/jars/mysql-connector-java-5.1.49.jar"
KAFKA_PKG="org.apache.spark:spark-streaming-kafka-0-10_2.12:3.1.2"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo "=========================================="
echo "  Spark Streaming 实时分析任务启动"
echo "=========================================="

# 查找 MySQL JDBC 驱动
if [ ! -f "$MYSQL_JAR" ]; then
    MYSQL_JAR=$(find /usr/share/java /opt -name "mysql-connector-java*.jar" 2>/dev/null | head -1)
fi

SPARK_OPTS="--master local[*] --driver-memory 1g"
if [ -n "$MYSQL_JAR" ] && [ -f "$MYSQL_JAR" ]; then
    SPARK_OPTS="$SPARK_OPTS --jars $MYSQL_JAR"
fi
SPARK_OPTS="$SPARK_OPTS --packages $KAFKA_PKG"

# 启动 R1 实时工单监控 (含 R3/R5/R6)
echo -e "${YELLOW}[1/2] 启动 R1 实时工单监控 ...${NC}"
nohup spark-submit $SPARK_OPTS \
    "$SCRIPT_DIR/R1_realtime_order_monitor.py" \
    > /tmp/spark_r1_streaming.log 2>&1 &
R1_PID=$!
echo -e "${GREEN}  R1 已启动, PID: $R1_PID, 日志: /tmp/spark_r1_streaming.log${NC}"

sleep 5

# 启动 R2 实时健康告警 (含 R4)
echo -e "${YELLOW}[2/2] 启动 R2 实时健康告警 ...${NC}"
nohup spark-submit $SPARK_OPTS \
    "$SCRIPT_DIR/R2_health_alert.py" \
    > /tmp/spark_r2_streaming.log 2>&1 &
R2_PID=$!
echo -e "${GREEN}  R2 已启动, PID: $R2_PID, 日志: /tmp/spark_r2_streaming.log${NC}"

echo ""
echo "=========================================="
echo "  Spark Streaming 实时任务全部启动完成"
echo "=========================================="
echo "  R1 工单监控 PID: $R1_PID"
echo "  R2 健康告警 PID: $R2_PID"
echo ""
echo "  查看日志:"
echo "    tail -f /tmp/spark_r1_streaming.log"
echo "    tail -f /tmp/spark_r2_streaming.log"
echo ""
echo "  停止所有 Streaming 任务:"
echo "    pkill -f 'R1_realtime_order_monitor'"
echo "    pkill -f 'R2_health_alert'"
echo "=========================================="
