# 引入数据库和redis缓存
from mysql_pool import *
from redis_pool import *

# 引入协程库
import gevent
# 引入猴子补丁
from gevent import monkey
# 将协程从队列执行改为并列执行操作。
monkey.patch_all()


# 引入json
import json

# 定义时间间隔变量
wait_time = 3

# 定义存储学生数据的函数
def save_student_redis():
    # 定义一个死循环
    while True:
        # 从缓存中提取学生数据清空之后，重新导入新数据
        keys = redis_client.keys('stu_info:*')
        if len(keys) > 0:
            redis_client.delete(*keys)

        # 重新读取数据写入缓存
        cursor.execute('select sno,sname,ssex,sage from student order by sno desc limit 5')
        res = cursor.fetchall()

        # 通过循环将数据读出来，以字符串类型逐条存入缓入
        for row in res:
            # 定义一个变量名的键值，用来做（伪）列表主键
            key = f'stu_info:{row["sno"]}'
            # 定义变量值，将字典类型数据转成json
            value = json.dumps(row)
            # 将键和值以字符串变量的形式存入缓存
            redis_client.set(key, value)
        print('学生数据更新完成')

        # 设置间隔时间
        gevent.sleep(wait_time)

# 定义存储新闻数据的函数
def save_news_redis():
    # 定义一个死循环
    while True:
        # 从缓存中提取学生数据清空之后，重新导入新数据
        keys = redis_client.keys('news_info:*')
        if len(keys) > 0:
            redis_client.delete(*keys)

        # 重新读取数据写入缓存
        cursor.execute('select id,title,content from news order by id desc limit 5')
        res = cursor.fetchall()

        # 通过循环将数据读出来，以字符串类型逐条存入缓入
        for row in res:
            # 定义一个变量名的键值，用来做（伪）列表主键
            key = f'news_info:{row["id"]}'
            # 定义变量值，将字典类型数据转成json
            value = json.dumps(row)
            # 将键和值以字符串变量的形式存入缓存
            redis_client.set(key, value)
        print('新闻数据更新完成')
        # 设置间隔时间
        gevent.sleep(wait_time)

# 定义存储新浪今日新闻数据的函数
def save_sina_news_redis():
    # 定义一个死循环
    while True:
        # 从缓存中提取新浪数据清空之后，重新导入新数据
        keys = redis_client.keys('sina_info:*')
        if len(keys) > 0:
            redis_client.delete(*keys)

            # 引入urllib.request 可以获取指定网址中的源代码
            import urllib.request
            # 通过urllib.request获取指定网址中的源码
            html_code = urllib.request.urlopen('http://127.0.0.1:8000/')
            # 通过json.load(html_code)将源码通过json转成原类型
            sina_list = json.load(html_code)
            # 获取新浪新闻的数据=============================================
            # 定义一个序号
            index = 1
            # 通过循环将数据读出来，以字符串类型逐条存入缓入
            for row in sina_list:
                # 定义一个变量名的键值，用来做（伪）列表主键
                key = f'sina_info:{index}'
                # 定义变量值，将字典类型数据转成json
                value = json.dumps(row)
                # 将键和值以字符串变量的形式存入缓存
                redis_client.set(key, value)
                # 将序号+1
                index = index + 1
        print('新浪今日新闻爬取完成')
        # 设置间隔时间
        gevent.sleep(wait_time)


# 定义任务队列
work_student_redis = gevent.spawn(save_student_redis)
work_news_redis    = gevent.spawn(save_news_redis)
work_sina_redis    = gevent.spawn(save_sina_news_redis)

# 将任务队列加入协程任务中等待执行
gevent.joinall(  [ work_student_redis , work_news_redis , work_sina_redis ]  )
