"""
L1 离线分析 — 各社区老人数量分布
使用 PySpark 从 MySQL 读取 elder_info 和 community_info，
按社区统计老人总数及占比，结果写入 spark_l1_community_elder 表。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pyspark.sql import functions as F
from utils.spark_utils import get_spark_session, read_mysql, write_mysql

def main():
    spark = get_spark_session("L1_CommunityElderDistribution")

    # 读取表
    elder_df = read_mysql(spark, "elder_info")
    community_df = read_mysql(spark, "community_info")

    # 统计每个社区的老人数量
    elder_count = elder_df.groupBy("community_id") \
        .agg(F.count("elder_id").alias("elder_count"))

    # 计算总人数用于算占比
    total = elder_df.count()

    # 关联社区名称
    result = elder_count.join(community_df, on="community_id", how="inner") \
        .select(
            community_df["community_name"],
            elder_count["elder_count"],
            F.round(elder_count["elder_count"] / F.lit(total) * 100, 2).alias("ratio")
        ) \
        .withColumn("update_time", F.current_timestamp()) \
        .orderBy(F.desc("elder_count"))

    # 写入结果表
    write_mysql(result, "spark_l1_community_elder")
    print(f"[L1] 各社区老人数量分布分析完成, 共 {result.count()} 条记录, 总老人数: {total}")

    spark.stop()

if __name__ == "__main__":
    main()
