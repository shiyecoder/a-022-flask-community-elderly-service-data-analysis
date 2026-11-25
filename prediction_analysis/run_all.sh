#!/bin/bash
# ============================================================
# 预测分析一键执行脚本
# 使用 spark-submit 依次运行 P1 ~ P4 预测分析任务
# 使用方法: bash run_all.sh
# ============================================================

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
MYSQL_JAR="${SPARK_HOME}/jars/mysql-connector-java-5.1.49.jar"

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo "=========================================="
echo "  预测分析任务开始执行 (P1 ~ P4)"
echo "=========================================="

# 查找 MySQL JDBC 驱动
if [ ! -f "$MYSQL_JAR" ]; then
    MYSQL_JAR=$(find /usr/share/java /opt -name "mysql-connector-java*.jar" 2>/dev/null | head -1)
fi

SPARK_CMD="spark-submit --master local[*] --driver-memory 2g"
if [ -n "$MYSQL_JAR" ] && [ -f "$MYSQL_JAR" ]; then
    SPARK_CMD="$SPARK_CMD --jars $MYSQL_JAR"
fi

# 先清空旧的评估指标
echo -e "${YELLOW}清理旧的模型评估指标...${NC}"
mysql -u root -p123456 elder_care -e "TRUNCATE TABLE spark_model_metrics;" 2>/dev/null

SCRIPTS=(
    "P1_service_demand_prediction.py"
    "P2_health_risk_prediction.py"
    "P3_satisfaction_prediction.py"
    "P4_peak_period_prediction.py"
)

TOTAL=${#SCRIPTS[@]}
SUCCESS=0
FAIL=0

for i in "${!SCRIPTS[@]}"; do
    NUM=$((i + 1))
    SCRIPT="${SCRIPTS[$i]}"
    echo -e "\n${YELLOW}[$NUM/$TOTAL] 执行 $SCRIPT ...${NC}"
    
    $SPARK_CMD "$SCRIPT_DIR/$SCRIPT"
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}  ✓ $SCRIPT 执行成功${NC}"
        SUCCESS=$((SUCCESS + 1))
    else
        echo -e "${RED}  ✗ $SCRIPT 执行失败${NC}"
        FAIL=$((FAIL + 1))
    fi
done

# 查看模型评估汇总
echo -e "\n${YELLOW}运行模型评估汇总...${NC}"
$SPARK_CMD "$SCRIPT_DIR/model_evaluation.py"

echo ""
echo "=========================================="
echo "  预测分析执行完成!"
echo "  成功: $SUCCESS / $TOTAL"
if [ $FAIL -gt 0 ]; then
    echo -e "  ${RED}失败: $FAIL / $TOTAL${NC}"
fi
echo "=========================================="
