# 安装数据库连接池模块：pip install dbutils
from dbutils.pooled_db import PooledDB
import pymysql

# 创建数据库连接池
pool = PooledDB(
    creator=pymysql,
    host='localhost',
    user='Mr.le',
    password='123456',
    db='mystudent',
    maxconnections=100,
    maxcached=20,
    blocking=True,
    port=3306,
    # ping=1：取连接前先探活，连接已断开则自动重连。
    # 解决服务长时间空闲后 MySQL 断开、继续用旧 cursor 报错导致连接被关闭的问题
    ping=1,
    cursorclass=pymysql.cursors.DictCursor
)


def db_insert(sql, params):
    """执行插入"""
    conn = pool.connection()
    cursor = conn.cursor()
    try:
        cursor.execute(sql, params)
        conn.commit()
        return cursor.rowcount
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cursor.close()
        conn.close()


def db_query(sql, params=None):
    """执行查询"""
    conn = pool.connection()
    cursor = conn.cursor()
    try:
        cursor.execute(sql, params)
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


if __name__ == '__main__':
    # 测试
    res = db_query('select * from student')
    print("student查询结果：", res)

    insert_sql = "INSERT INTO news(title,content,url) VALUES(%s,%s,%s)"
    insert_params = ("测试标题", "测试内容", "https://demo.com")
    row_num = db_insert(insert_sql, insert_params)
    print(f"插入完成，影响行数：{row_num}")

    news_list = db_query("select * from news")
    print("news表全部数据：", news_list)

# 为兼容 app.py / checkFunc.py 中 `from mysql_pool import *` 后直接使用 cursor/conn
conn = pool.connection()
cursor = conn.cursor()