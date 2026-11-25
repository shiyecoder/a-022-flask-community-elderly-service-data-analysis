"""
P1 预测分析 — 未来服务需求量预测
使用 Spark MLlib 线性回归，基于历史月度工单量预测未来3个月的需求
特征: 月份序号、星期权重、历史工单量
目标: 工单数量
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'offline_analysis'))

from pyspark.sql import functions as F
from pyspark.sql.types import IntegerType
from pyspark.sql.window import Window
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.regression import LinearRegression
from pyspark.ml.evaluation import RegressionEvaluator
from utils.spark_utils import get_spark_session, read_mysql, write_mysql


def main():
    spark = get_spark_session("P1_ServiceDemandPrediction")

    order_df = read_mysql(spark, "service_order")

    # 按月统计工单数量
    monthly = order_df.withColumn("month_str", F.date_format("create_time", "yyyy-MM")) \
        .groupBy("month_str") \
        .agg(F.count("order_id").alias("order_count")) \
        .orderBy("month_str")

    # 添加月份序号特征
    w = Window.orderBy("month_str")
    monthly = monthly.withColumn("month_idx", F.row_number().over(w).cast(IntegerType()))

    # 提取月份数字 (1-12) 作为季节特征
    monthly = monthly.withColumn("month_num",
        F.month(F.concat(F.col("month_str"), F.lit("-01")).cast("date")).cast(IntegerType()))

    # 构建特征向量
    assembler = VectorAssembler(inputCols=["month_idx", "month_num"], outputCol="features")
    data = assembler.transform(monthly).select("month_str", "month_idx", "month_num", "features", "order_count")

    # 训练线性回归模型
    lr = LinearRegression(featuresCol="features", labelCol="order_count",
                          maxIter=100, regParam=0.01, elasticNetParam=0.5)
    model = lr.fit(data)

    # 评估模型
    predictions = model.transform(data)
    evaluator_rmse = RegressionEvaluator(labelCol="order_count", predictionCol="prediction", metricName="rmse")
    evaluator_r2 = RegressionEvaluator(labelCol="order_count", predictionCol="prediction", metricName="r2")
    rmse = evaluator_rmse.evaluate(predictions)
    r2 = evaluator_r2.evaluate(predictions)
    print(f"[P1] 线性回归模型 — RMSE: {rmse:.2f}, R²: {r2:.4f}")

    # 生成未来3个月的预测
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

    # 组装结果: 历史数据(actual+predicted) + 未来数据(only predicted)
    history = predictions.select(
        F.col("month_str").alias("month"),
        F.col("order_count").cast(IntegerType()).alias("actual_count"),
        F.round("prediction").cast(IntegerType()).alias("predicted_count"),
        F.lit(0).alias("is_forecast")
    )
    forecast = future_pred.select(
        F.col("month_str").alias("month"),
        F.lit(None).cast(IntegerType()).alias("actual_count"),
        F.round("prediction").cast(IntegerType()).alias("predicted_count"),
        F.lit(1).alias("is_forecast")
    )

    result = history.unionByName(forecast) \
        .withColumn("update_time", F.current_timestamp()) \
        .orderBy("month")

    write_mysql(result, "spark_p1_demand_pred")

    # 保存模型评估指标
    metrics = spark.createDataFrame([
        ("P1", "LinearRegression", "RMSE", float(rmse)),
        ("P1", "LinearRegression", "R2", float(r2)),
    ], ["model_name", "algorithm", "metric_name", "metric_value"])
    metrics = metrics.withColumn("update_time", F.current_timestamp())
    write_mysql(metrics, "spark_model_metrics", mode="append")

    # 持久化保存模型
    model_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "P1_linear_regression")
    model.save(model_path)
    print(f"[P1] 模型已保存到 {model_path}")

    print(f"[P1] 服务需求量预测完成, 历史 {history.count()} 条, 预测 {forecast.count()} 条")
    spark.stop()


if __name__ == "__main__":
    main()
