"""
Spark 工具模块 — JDBC 连接 / 读写 MySQL
"""
import os

# MySQL JDBC 配置
MYSQL_HOST = os.environ.get('DB_HOST', '127.0.0.1')
MYSQL_PORT = os.environ.get('DB_PORT', '3306')
MYSQL_USER = os.environ.get('DB_USER', 'root')
MYSQL_PASSWORD = os.environ.get('DB_PASSWORD', '123456')
MYSQL_DB = os.environ.get('DB_NAME', 'elder_care')

JDBC_URL = f"jdbc:mysql://{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}?useSSL=false&useUnicode=true&characterEncoding=UTF-8&serverTimezone=Asia/Shanghai"
JDBC_DRIVER = "com.mysql.jdbc.Driver"

JDBC_PROPS = {
    "user": MYSQL_USER,
    "password": MYSQL_PASSWORD,
    "driver": JDBC_DRIVER,
}


def get_spark_session(app_name="ElderCareAnalysis"):
    """
    创建 SparkSession，自动配置 MySQL JDBC 驱动
    """
    from pyspark.sql import SparkSession
    spark = SparkSession.builder \
        .appName(app_name) \
        .config("spark.sql.shuffle.partitions", "4") \
        .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer") \
        .getOrCreate()
    spark.sparkContext.setLogLevel("WARN")
    return spark


def read_mysql(spark, table_name):
    """从 MySQL 读取一张表为 Spark DataFrame"""
    return spark.read.jdbc(url=JDBC_URL, table=table_name, properties=JDBC_PROPS)


def write_mysql(df, table_name, mode="overwrite"):
    """
    将 Spark DataFrame 写入 MySQL 表
    mode: overwrite / append
    """
    df.write.jdbc(url=JDBC_URL, table=table_name, mode=mode, properties=JDBC_PROPS)


def truncate_and_write(df, table_name):
    """先清空目标表再写入（用 overwrite 模式）"""
    write_mysql(df, table_name, mode="overwrite")
