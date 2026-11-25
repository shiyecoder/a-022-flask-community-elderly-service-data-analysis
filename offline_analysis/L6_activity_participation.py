"""
L6 离线分析 — 老人活动参与度分析
使用 PySpark 统计各类活动的参与人次、平均时长、平均评分
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pyspark.sql import functions as F
from utils.spark_utils import get_spark_session, read_mysql, write_mysql

def main():
    spark = get_spark_session("L6_ActivityParticipation")

    record_df = read_mysql(spark, "activity_record")
    activity_df = read_mysql(spark, "activity_info")

    result = record_df.join(activity_df, on="activity_id", how="inner") \
        .groupBy(activity_df["activity_type"]) \
        .agg(
            F.count("record_id").alias("participants"),
            F.round(F.avg("duration"), 1).alias("avg_duration"),
            F.round(F.avg("rating"), 2).alias("avg_rating"),
        ) \
        .withColumn("update_time", F.current_timestamp()) \
        .orderBy(F.desc("participants"))

    write_mysql(result, "spark_l6_activity")
    print(f"[L6] 活动参与度分析完成, 共 {result.count()} 条记录")

    spark.stop()

if __name__ == "__main__":
    main()
