"""
数据生成器工具函数
提供数据库连接和批量插入等通用功能
"""
import pymysql
from config import DB_CONFIG


def get_conn():
    """获取数据库连接"""
    return pymysql.connect(**DB_CONFIG)


def batch_insert(conn, sql, data, batch_size=2000):
    """批量插入数据"""
    cur = conn.cursor()
    for i in range(0, len(data), batch_size):
        cur.executemany(sql, data[i:i + batch_size])
        conn.commit()
    cur.close()


def clear_table(conn, table_name):
    """清空表数据"""
    cur = conn.cursor()
    cur.execute(f"DELETE FROM {table_name}")
    conn.commit()
    cur.close()


def count_table(conn, table_name):
    """统计表中的记录数"""
    cur = conn.cursor()
    cur.execute(f"SELECT COUNT(*) FROM {table_name}")
    cnt = cur.fetchone()[0]
    cur.close()
    return cnt


def print_summary(conn, tables):
    """打印数据量统计汇总"""
    total = 0
    print("\n数据量汇总:")
    for t in tables:
        cnt = count_table(conn, t)
        total += cnt
        print(f"  {t}: {cnt:,} 条")
    print(f"\n总计: {total:,} 条")
    return total
