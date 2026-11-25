"""
L7 离线分析 — 居住状态与服务需求关联分析
使用 PySpark 分析不同居住状态老人的服务类型偏好
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pyspark.sql import functions as F
from utils.spark_utils import get_spark_session, read_mysql, write_mysql

def main():
    spark = get_spark_session("L7_LivingServiceCorrelation")

    order_df = read_mysql(spark, "service_order")
    elder_df = read_mysql(spark, "elder_info")

    result = order_df.join(elder_df, on="elder_id", how="inner") \
        .groupBy(elder_df["living_status"], order_df["service_type"]) \
        .agg(F.count("order_id").alias("order_count")) \
        .withColumn("update_time", F.current_timestamp()) \
        .orderBy("living_status", F.desc("order_count"))

    write_mysql(result, "spark_l7_living_service")
    print(f"[L7] 居住状态与服务需求关联分析完成, 共 {result.count()} 条记录")

    spark.stop()

if __name__ == "__main__":
    main()
