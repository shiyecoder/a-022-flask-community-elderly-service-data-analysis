"""
P2 预测分析 — 老人健康风险预测
使用 Spark MLlib 逻辑回归/决策树，基于健康档案+监测数据预测异常概率
特征: 年龄、慢性病种类数、残障等级、历史异常次数、平均心率、平均血压、平均血糖
目标: 风险等级 (低/中/高)
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'offline_analysis'))

from pyspark.sql import functions as F
from pyspark.sql.types import IntegerType, FloatType
from pyspark.sql.functions import udf
from pyspark.ml.feature import VectorAssembler, StringIndexer
from pyspark.ml.classification import DecisionTreeClassifier
from pyspark.ml.evaluation import MulticlassClassificationEvaluator
from utils.spark_utils import get_spark_session, read_mysql, write_mysql


def main():
    spark = get_spark_session("P2_HealthRiskPrediction")

    elder_df = read_mysql(spark, "elder_info")
    health_df = read_mysql(spark, "health_record")
    monitor_df = read_mysql(spark, "health_monitor")

    # 计算每位老人的监测统计
    monitor_stats = monitor_df.groupBy("elder_id").agg(
        F.avg("heart_rate").alias("avg_heart_rate"),
        F.avg("systolic_bp").alias("avg_systolic_bp"),
        F.avg("diastolic_bp").alias("avg_diastolic_bp"),
        F.avg("blood_sugar").alias("avg_blood_sugar"),
        F.avg("body_temperature").alias("avg_temperature"),
        F.avg("spo2").alias("avg_spo2"),
        F.sum("is_abnormal").alias("abnormal_count"),
        F.count("monitor_id").alias("monitor_count"),
    )

    # 计算慢性病种类数
    health_features = health_df.withColumn("disease_count",
        F.when(F.col("chronic_disease") == "无", 0)
         .otherwise(F.size(F.split(F.col("chronic_disease"), ",")))
    ).withColumn("disability_score",
        F.when(F.col("disability_level") == "无", 0)
         .when(F.col("disability_level") == "轻度", 1)
         .when(F.col("disability_level") == "中度", 2)
         .otherwise(3)
    )

    # 合并特征
    data = elder_df.select("elder_id", "name", "age") \
        .join(health_features.select("elder_id", "disease_count", "disability_score"), on="elder_id", how="inner") \
        .join(monitor_stats, on="elder_id", how="left")

    # 填充空值
    data = data.fillna({
        'avg_heart_rate': 75.0, 'avg_systolic_bp': 120.0, 'avg_diastolic_bp': 80.0,
        'avg_blood_sugar': 5.5, 'avg_temperature': 36.5, 'avg_spo2': 97.0,
        'abnormal_count': 0, 'monitor_count': 0
    })

    # 计算异常率
    data = data.withColumn("abnormal_rate",
        F.when(F.col("monitor_count") > 0,
               F.col("abnormal_count") / F.col("monitor_count"))
        .otherwise(0.0))

    # 定义风险等级标签 (用于训练)
    data = data.withColumn("risk_label",
        F.when((F.col("disease_count") == 0) & (F.col("abnormal_rate") < 0.15), 0)  # 低风险
         .when((F.col("disease_count") >= 2) | (F.col("abnormal_rate") >= 0.35), 2)  # 高风险
         .otherwise(1)  # 中风险
    )

    # 特征组装
    feature_cols = ["age", "disease_count", "disability_score",
                    "avg_heart_rate", "avg_systolic_bp", "avg_diastolic_bp",
                    "avg_blood_sugar", "avg_temperature", "avg_spo2",
                    "abnormal_rate"]

    assembler = VectorAssembler(inputCols=feature_cols, outputCol="features")
    ml_data = assembler.transform(data)

    # 拆分训练集和测试集
    train_data, test_data = ml_data.randomSplit([0.8, 0.2], seed=42)

    # 训练决策树分类器
    dt = DecisionTreeClassifier(featuresCol="features", labelCol="risk_label",
                                 maxDepth=5, maxBins=32)
    model = dt.fit(train_data)

    # 评估模型
    predictions = model.transform(test_data)
    evaluator = MulticlassClassificationEvaluator(
        labelCol="risk_label", predictionCol="prediction", metricName="accuracy")
    accuracy = evaluator.evaluate(predictions)
    print(f"[P2] 决策树模型 — 准确率: {accuracy:.4f}")

    # 对所有老人进行预测
    all_pred = model.transform(ml_data)

    # 转换预测结果为风险等级文字
    risk_map = {0: '低风险', 1: '中风险', 2: '高风险'}
    all_pred = all_pred.withColumn("risk_level",
        F.when(F.col("prediction") == 0, "低风险")
         .when(F.col("prediction") == 1, "中风险")
         .otherwise("高风险"))

    # 计算风险概率(使用 UDF 从 probability vector 中提取对应类别的概率)
    @udf(FloatType())
    def extract_prob(probability, prediction):
        try:
            idx = int(prediction)
            return float(round(probability[idx], 4))
        except Exception:
            return 0.0

    all_pred = all_pred.withColumn("risk_score",
        extract_prob(F.col("probability"), F.col("prediction")))

    # R结果1: 风险等级统计
    risk_summary = all_pred.groupBy("risk_level") \
        .agg(F.count("elder_id").alias("count")) \
        .withColumn("update_time", F.current_timestamp())
    write_mysql(risk_summary, "spark_p2_health_risk")

    # 结果2: 高风险老人详情（TOP 50）
    risk_detail = all_pred.filter(F.col("risk_level") == "高风险") \
        .select(
            F.col("elder_id"),
            F.col("name").alias("elder_name"),
            F.col("age"),
            F.col("risk_score"),
            F.col("risk_level"),
        ) \
        .withColumn("update_time", F.current_timestamp()) \
        .orderBy(F.desc("risk_score")) \
        .limit(50)
    write_mysql(risk_detail, "spark_p2_health_risk_detail")

    # 保存模型评估指标
    metrics = spark.createDataFrame([
        ("P2", "DecisionTree", "Accuracy", float(accuracy)),
    ], ["model_name", "algorithm", "metric_name", "metric_value"])
    metrics = metrics.withColumn("update_time", F.current_timestamp())
    write_mysql(metrics, "spark_model_metrics", mode="append")

    # 持久化保存模型
    model_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "P2_decision_tree")
    model.save(model_path)
    print(f"[P2] 模型已保存到 {model_path}")

    print(f"[P2] 健康风险预测完成, 总人数: {all_pred.count()}, 高风险: {risk_detail.count()}")
    spark.stop()


if __name__ == "__main__":
    main()
