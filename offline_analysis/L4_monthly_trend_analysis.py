"""
L4 离线分析 — 月度服务工单趋势分析
使用 PySpark 按月份+服务大类统计工单量变化趋势
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pyspark.sql import functions as F
from utils.spark_utils import get_spark_session, read_mysql, write_mysql

def main():
    spark = get_spark_session("L4_MonthlyTrendAnalysis")

    order_df = read_mysql(spark, "service_order")

    result = order_df.withColumn("month", F.date_format("create_time", "yyyy-MM")) \
        .groupBy("month", "service_type") \
        .agg(F.count("order_id").alias("order_count")) \
        .withColumn("update_time", F.current_timestamp()) \
        .orderBy("month", "service_type")

    write_mysql(result, "spark_l4_monthly_trend")
    print(f"[L4] 月度工单趋势分析完成, 共 {result.count()} 条记录")

    spark.stop()

if __name__ == "__main__":
    main()
