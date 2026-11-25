"""
L3 离线分析 — 各类服务工单量统计
使用 PySpark 按服务大类统计工单数量及占比
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pyspark.sql import functions as F
from utils.spark_utils import get_spark_session, read_mysql, write_mysql

def main():
    spark = get_spark_session("L3_ServiceTypeStatistics")

    order_df = read_mysql(spark, "service_order")
    total = order_df.count()

    result = order_df.groupBy("service_type") \
        .agg(F.count("order_id").alias("order_count")) \
        .withColumn("ratio", F.round(F.col("order_count") / F.lit(total) * 100, 2)) \
        .withColumn("update_time", F.current_timestamp()) \
        .orderBy(F.desc("order_count"))

    write_mysql(result, "spark_l3_service_type")
    print(f"[L3] 各类服务工单量统计完成, 共 {result.count()} 条记录, 总工单数: {total}")

    spark.stop()

if __name__ == "__main__":
    main()
