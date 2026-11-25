"""
L8 离线分析 — 费用结算统计分析
使用 PySpark 分析各社区费用、补贴占比、自付占比、支付方式分布
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pyspark.sql import functions as F
from utils.spark_utils import get_spark_session, read_mysql, write_mysql

def main():
    spark = get_spark_session("L8_CostAnalysis")

    cost_df = read_mysql(spark, "cost_record")
    community_df = read_mysql(spark, "community_info")

    # 各社区费用统计
    community_cost = cost_df.join(community_df, on="community_id", how="inner") \
        .groupBy(community_df["community_name"]) \
        .agg(
            F.round(F.sum("total_cost"), 2).alias("total_cost"),
            F.round(F.sum("subsidy_amount"), 2).alias("subsidy_amount"),
            F.round(F.sum("insurance_amount"), 2).alias("insurance_amount"),
            F.round(F.sum("self_pay_amount"), 2).alias("self_pay_amount"),
        ) \
        .withColumn("update_time", F.current_timestamp()) \
        .orderBy(F.desc("total_cost"))

    write_mysql(community_cost, "spark_l8_cost")

    # 支付方式分布
    pay_method = cost_df.groupBy("pay_method") \
        .agg(F.count("cost_id").alias("count")) \
        .withColumn("update_time", F.current_timestamp()) \
        .orderBy(F.desc("count"))

    write_mysql(pay_method, "spark_l8_pay_method")

    print(f"[L8] 费用结算统计完成, 社区费用 {community_cost.count()} 条, 支付方式 {pay_method.count()} 条")

    spark.stop()

if __name__ == "__main__":
    main()
