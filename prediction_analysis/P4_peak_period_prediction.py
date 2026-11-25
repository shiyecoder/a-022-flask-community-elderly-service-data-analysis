"""
P4 预测分析 — 服务高峰时段预测
使用 Spark MLlib 随机森林，基于历史时段数据预测各时段的工单量
特征: 时段(0-23)、星期(1-7)、月份(1-12)
目标: 工单量
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'offline_analysis'))

from pyspark.sql import functions as F
from pyspark.sql.types import IntegerType
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.regression import RandomForestRegressor
from pyspark.ml.evaluation import RegressionEvaluator
from utils.spark_utils import get_spark_session, read_mysql, write_mysql


def main():
    spark = get_spark_session("P4_PeakPeriodPrediction")

    order_df = read_mysql(spark, "service_order")

    # 提取时间特征
    order_with_features = order_df.withColumn("hour", F.hour("create_time").cast(IntegerType())) \
        .withColumn("dayofweek", F.dayofweek("create_time").cast(IntegerType())) \
        .withColumn("month_num", F.month("create_time").cast(IntegerType()))

    # 按 (hour, dayofweek, month_num) 统计工单量
    hourly_data = order_with_features.groupBy("hour", "dayofweek", "month_num") \
        .agg(F.count("order_id").alias("order_count"))

    # 构建特征向量
    assembler = VectorAssembler(inputCols=["hour", "dayofweek", "month_num"], outputCol="features")
    data = assembler.transform(hourly_data)

    # 拆分训练集和测试集
    train_data, test_data = data.randomSplit([0.8, 0.2], seed=42)

    # 训练随机森林回归器
    rf = RandomForestRegressor(featuresCol="features", labelCol="order_count",
                                numTrees=50, maxDepth=8, seed=42)
    model = rf.fit(train_data)

    # 评估
    predictions = model.transform(test_data)
    evaluator_rmse = RegressionEvaluator(labelCol="order_count", predictionCol="prediction", metricName="rmse")
    evaluator_mae = RegressionEvaluator(labelCol="order_count", predictionCol="prediction", metricName="mae")
    rmse = evaluator_rmse.evaluate(predictions)
    mae = evaluator_mae.evaluate(predictions)
    print(f"[P4] 随机森林模型 — RMSE: {rmse:.2f}, MAE: {mae:.2f}")

    # 按时段汇总实际工单数和预测工单数
    all_pred = model.transform(data)

    # 按 hour 汇总
    hour_actual = data.groupBy("hour") \
        .agg(F.sum("order_count").alias("actual_count"))

    hour_predicted = all_pred.groupBy("hour") \
        .agg(F.round(F.sum("prediction")).cast(IntegerType()).alias("predicted_count"))

    # 合并实际值和预测值
    result = hour_actual.join(hour_predicted, on="hour", how="inner")

    # 判断是否为高峰时段 (预测工单量超过平均值的 1.3 倍)
    avg_count = result.agg(F.avg("predicted_count")).collect()[0][0] or 1
    threshold = avg_count * 1.3

    result = result.withColumn("is_peak",
        F.when(F.col("predicted_count") > threshold, 1).otherwise(0)) \
        .withColumn("update_time", F.current_timestamp()) \
        .orderBy("hour")

    write_mysql(result, "spark_p4_peak_period")

    # 保存评估指标
    metrics = spark.createDataFrame([
        ("P4", "RandomForest", "RMSE", float(rmse)),
        ("P4", "RandomForest", "MAE", float(mae)),
    ], ["model_name", "algorithm", "metric_name", "metric_value"])
    metrics = metrics.withColumn("update_time", F.current_timestamp())
    write_mysql(metrics, "spark_model_metrics", mode="append")

    # 持久化保存模型
    model_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "P4_random_forest")
    model.save(model_path)
    print(f"[P4] 模型已保存到 {model_path}")

    print(f"[P4] 高峰时段预测完成, 共 {result.count()} 个时段")
    spark.stop()


if __name__ == "__main__":
    main()
