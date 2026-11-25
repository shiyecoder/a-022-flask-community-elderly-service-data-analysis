import pymysql
from config import Config

def get_db():
    return pymysql.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME,
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )

def query(sql, args=None):
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall()
    finally:
        conn.close()

def query_one(sql, args=None):
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchone()
    finally:
        conn.close()

def execute(sql, args=None):
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, args)
            conn.commit()
            return cur.lastrowid
    finally:
        conn.close()

def execute_many(sql, args_list):
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.executemany(sql, args_list)
            conn.commit()
    finally:
        conn.close()

def paginate(sql, args=None, page=1, page_size=10):
    """分页查询，返回 {list, total, page, page_size, pages}"""
    # 计算总数
    count_sql = f"SELECT COUNT(*) as total FROM ({sql}) _t"
    total = query_one(count_sql, args)['total']
    pages = (total + page_size - 1) // page_size
    # 分页数据
    offset = (page - 1) * page_size
    page_sql = f"{sql} LIMIT {page_size} OFFSET {offset}"
    rows = query(page_sql, args)
    return {
        'list': rows,
        'total': total,
        'page': page,
        'page_size': page_size,
        'pages': pages
    }
