#!/bin/bash
# ============================================================
# 离线分析一键执行脚本
# 使用 spark-submit 依次运行 L1 ~ L9 所有离线分析任务
# 使用方法: bash run_all.sh
# ============================================================

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
MYSQL_JAR="${SPARK_HOME}/jars/mysql-connector-java-5.1.49.jar"

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo "=========================================="
echo "  离线分析任务开始执行 (L1 ~ L9)"
echo "=========================================="

# 如果 MYSQL JAR 不存在，尝试常见路径
if [ ! -f "$MYSQL_JAR" ]; then
    MYSQL_JAR=$(find /usr/share/java /opt -name "mysql-connector-java*.jar" 2>/dev/null | head -1)
fi

SPARK_CMD="spark-submit --master local[*] --driver-memory 1g"
if [ -n "$MYSQL_JAR" ] && [ -f "$MYSQL_JAR" ]; then
    SPARK_CMD="$SPARK_CMD --jars $MYSQL_JAR"
fi

SCRIPTS=(
    "L1_community_elder_distribution.py"
    "L2_age_health_distribution.py"
    "L3_service_type_statistics.py"
    "L4_monthly_trend_analysis.py"
    "L5_satisfaction_analysis.py"
    "L6_activity_participation.py"
    "L7_living_service_correlation.py"
    "L8_cost_analysis.py"
    "L9_staff_performance.py"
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

echo ""
echo "=========================================="
echo "  离线分析执行完成!"
echo "  成功: $SUCCESS / $TOTAL"
if [ $FAIL -gt 0 ]; then
    echo -e "  ${RED}失败: $FAIL / $TOTAL${NC}"
fi
echo "=========================================="
