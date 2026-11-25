"""
模型评估汇总 — 查询 spark_model_metrics 表中各模型的评估指标
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'offline_analysis'))

from pyspark.sql import functions as F
from utils.spark_utils import get_spark_session, read_mysql


def main():
    spark = get_spark_session("ModelEvaluation")

    metrics_df = read_mysql(spark, "spark_model_metrics")

    print("=" * 60)
    print("  模型评估指标汇总")
    print("=" * 60)

    # 按模型展示最新指标
    latest = metrics_df.groupBy("model_name", "algorithm", "metric_name") \
        .agg(
            F.last("metric_value").alias("value"),
            F.last("update_time").alias("update_time")
        ) \
        .orderBy("model_name", "metric_name")

    latest.show(50, truncate=False)

    # 各模型汇总
    models = metrics_df.select("model_name").distinct().collect()
    for row in models:
        model = row["model_name"]
        model_metrics = metrics_df.filter(F.col("model_name") == model)
        algo = model_metrics.first()["algorithm"]
        print(f"\n--- {model} ({algo}) ---")
        model_metrics.select("metric_name", "metric_value").show(truncate=False)

    print("=" * 60)
    spark.stop()


if __name__ == "__main__":
    main()
