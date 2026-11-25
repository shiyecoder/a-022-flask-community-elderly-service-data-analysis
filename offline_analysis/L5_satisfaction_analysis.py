"""
L5 离线分析 — 服务满意度多维分析
使用 PySpark 按服务类型统计多维满意度评分（综合/态度/质量/时效）
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pyspark.sql import functions as F
from utils.spark_utils import get_spark_session, read_mysql, write_mysql

def main():
    spark = get_spark_session("L5_SatisfactionAnalysis")

    eval_df = read_mysql(spark, "service_evaluation")

    result = eval_df.groupBy("service_type") \
        .agg(
            F.round(F.avg("score"), 2).alias("avg_score"),
            F.round(F.avg("attitude_score"), 2).alias("avg_attitude"),
            F.round(F.avg("quality_score"), 2).alias("avg_quality"),
            F.round(F.avg("timeliness_score"), 2).alias("avg_timeliness"),
        ) \
        .withColumn("update_time", F.current_timestamp()) \
        .orderBy("service_type")

    write_mysql(result, "spark_l5_satisfaction")
    print(f"[L5] 服务满意度多维分析完成, 共 {result.count()} 条记录")

    spark.stop()

if __name__ == "__main__":
    main()
