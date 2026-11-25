"""
L9 离线分析 — 服务人员绩效排行
使用 PySpark 统计每个服务人员的接单量、完成率、平均评分并排名
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pyspark.sql import functions as F
from pyspark.sql.functions import when, col
from utils.spark_utils import get_spark_session, read_mysql, write_mysql

def main():
    spark = get_spark_session("L9_StaffPerformance")

    staff_df = read_mysql(spark, "staff_info")
    order_df = read_mysql(spark, "service_order")
    eval_df = read_mysql(spark, "service_evaluation")

    # 统计每个员工的接单量和完成量
    order_stats = order_df.groupBy("staff_id") \
        .agg(
            F.count("order_id").alias("order_count"),
            F.sum(when(col("order_status").isin("已完成", "已评价"), 1).otherwise(0)).alias("completed_count")
        )

    # 统计每个员工的平均评分
    eval_stats = eval_df.groupBy("staff_id") \
        .agg(F.round(F.avg("score"), 2).alias("avg_score"))

    # 关联员工信息
    result = staff_df.join(order_stats, on="staff_id", how="left") \
        .join(eval_stats, on="staff_id", how="left") \
        .select(
            staff_df["name"].alias("staff_name"),
            staff_df["service_category"],
            staff_df["skill_level"],
            F.coalesce(order_stats["order_count"], F.lit(0)).alias("order_count"),
            F.coalesce(order_stats["completed_count"], F.lit(0)).alias("completed_count"),
            F.coalesce(eval_stats["avg_score"], F.lit(0.0)).alias("avg_score"),
        ) \
        .withColumn("update_time", F.current_timestamp()) \
        .orderBy(F.desc("avg_score"), F.desc("order_count")) \
        .limit(20)

    write_mysql(result, "spark_l9_staff_perf")
    print(f"[L9] 服务人员绩效排行分析完成, 共 {result.count()} 条记录")

    spark.stop()

if __name__ == "__main__":
    main()
