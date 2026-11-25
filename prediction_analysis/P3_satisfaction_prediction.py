"""
P3 预测分析 — 服务满意度趋势预测
使用 Spark MLlib 线性回归预测各月份的平均满意度趋势
特征: 月份序号、月份数字
目标: 平均满意度评分
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'offline_analysis'))

from pyspark.sql import functions as F
from pyspark.sql.types import IntegerType, FloatType
from pyspark.sql.window import Window
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.regression import LinearRegression
from pyspark.ml.evaluation import RegressionEvaluator
from utils.spark_utils import get_spark_session, read_mysql, write_mysql


def main():
    spark = get_spark_session("P3_SatisfactionPrediction")

    eval_df = read_mysql(spark, "service_evaluation")

    # 按月份计算平均满意度
    monthly = eval_df.withColumn("month_str", F.date_format("eval_time", "yyyy-MM")) \
        .groupBy("month_str") \
        .agg(F.round(F.avg("score"), 2).alias("avg_score")) \
        .orderBy("month_str")

    # 添加特征
    w = Window.orderBy("month_str")
    monthly = monthly.withColumn("month_idx", F.row_number().over(w).cast(IntegerType()))
    monthly = monthly.withColumn("month_num",
        F.month(F.concat(F.col("month_str"), F.lit("-01")).cast("date")).cast(IntegerType()))

    # 构建特征向量
    assembler = VectorAssembler(inputCols=["month_idx", "month_num"], outputCol="features")
    data = assembler.transform(monthly)

    # 训练模型
    lr = LinearRegression(featuresCol="features", labelCol="avg_score",
                          maxIter=100, regParam=0.01, elasticNetParam=0.5)
    model = lr.fit(data)

    # 评估
    predictions = model.transform(data)
    evaluator_rmse = RegressionEvaluator(labelCol="avg_score", predictionCol="prediction", metricName="rmse")
    evaluator_r2 = RegressionEvaluator(labelCol="avg_score", predictionCol="prediction", metricName="r2")
    rmse = evaluator_rmse.evaluate(predictions)
    r2 = evaluator_r2.evaluate(predictions)
    print(f"[P3] 线性回归模型 — RMSE: {rmse:.4f}, R²: {r2:.4f}")

    # 预测未来3个月
    max_idx = data.agg(F.max("month_idx")).collect()[0][0]
    last_month = data.orderBy(F.desc("month_str")).first()["month_str"]

    future_data = []
    y, m = map(int, last_month.split('-'))
    for i in range(1, 4):
        nm = m + i
        ny = y
        if nm > 12:
            nm -= 12
            ny += 1
        future_data.append((f"{ny}-{nm:02d}", max_idx + i, nm))

    future_df = spark.createDataFrame(future_data, ["month_str", "month_idx", "month_num"])
    future_df = assembler.transform(future_df)
    future_pred = model.transform(future_df)

    # 组装结果
    history = predictions.select(
        F.col("month_str").alias("month"),
        F.col("avg_score").cast(FloatType()).alias("actual_score"),
        F.round("prediction", 2).cast(FloatType()).alias("predicted_score"),
        F.lit(0).alias("is_forecast")
    )
    forecast = future_pred.select(
        F.col("month_str").alias("month"),
        F.lit(None).cast(FloatType()).alias("actual_score"),
        F.round("prediction", 2).cast(FloatType()).alias("predicted_score"),
        F.lit(1).alias("is_forecast")
    )

    result = history.unionByName(forecast) \
        .withColumn("update_time", F.current_timestamp()) \
        .orderBy("month")

    write_mysql(result, "spark_p3_satisfaction_pred")

    # 保存评估指标
    metrics = spark.createDataFrame([
        ("P3", "LinearRegression", "RMSE", float(rmse)),
        ("P3", "LinearRegression", "R2", float(r2)),
    ], ["model_name", "algorithm", "metric_name", "metric_value"])
    metrics = metrics.withColumn("update_time", F.current_timestamp())
    write_mysql(metrics, "spark_model_metrics", mode="append")

    # 持久化保存模型
    model_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "P3_linear_regression")
    model.save(model_path)
    print(f"[P3] 模型已保存到 {model_path}")

    print(f"[P3] 满意度趋势预测完成, 历史 {history.count()} 条, 预测 {forecast.count()} 条")
    spark.stop()


if __name__ == "__main__":
    main()
