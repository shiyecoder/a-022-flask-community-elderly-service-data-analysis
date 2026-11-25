"""
L2 离线分析 — 老人年龄段与健康分布
使用 PySpark 统计各年龄段(60-69/70-79/80-89/90+)不同健康等级的人数
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pyspark.sql import functions as F
from pyspark.sql.functions import when, col
from utils.spark_utils import get_spark_session, read_mysql, write_mysql

def main():
    spark = get_spark_session("L2_AgeHealthDistribution")

    elder_df = read_mysql(spark, "elder_info")

    # 按年龄段分组
    result = elder_df.withColumn("age_group",
        when((col("age") >= 60) & (col("age") <= 69), "60-69岁")
        .when((col("age") >= 70) & (col("age") <= 79), "70-79岁")
        .when((col("age") >= 80) & (col("age") <= 89), "80-89岁")
        .otherwise("90岁以上")
    ).groupBy("age_group", "health_level") \
     .agg(F.count("elder_id").alias("count")) \
     .withColumn("update_time", F.current_timestamp()) \
     .orderBy("age_group", "health_level")

    write_mysql(result, "spark_l2_age_health")
    print(f"[L2] 老人年龄段与健康分布分析完成, 共 {result.count()} 条记录")

    spark.stop()

if __name__ == "__main__":
    main()
