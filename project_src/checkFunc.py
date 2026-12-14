import pymysql
# 引入数据库连接池
import mysql_pool
# 创建数据连接
conn = mysql_pool.conn
cursor = mysql_pool.cursor

# 引入request 用来接收外部传值
from flask import request

# 引入日志
import logging
import logging.config
# 配置日志配置文件
logging.config.fileConfig('logging.conf')
# 创建日志对象
logger = logging.getLogger('applog')

# 定义一个过滤函数，对指定的函数中操作数据库的过程进行校验
# 如果数据库操作有误，将错误记录到日志中。
def DBCatchError(func):
    # 当一个函数想同时接不定长列表和字典时，列表参数要在字典参数前面
    def wrapper(*args,**kwargs):
        # 检测传入的函数是否能正常执行
        try:
            # 强制开启一个事务
            conn.begin() # 之后执行的所有SQL语句必须提交才生能效
            print('这里是检测过程')
            # 执行传入函数，将函数结果接收过来并代替输出
            result = func(*args,**kwargs) # 在这执行的checkLogin
            return result
        except pymysql.MySQLError as e:
            # 将MYSQL报错信息存入日志
            logger.debug(e)
            # 获取用户IP地址
            client_ip = request.remote_addr
            logger.debug(f'用户IP地址：{client_ip}')

            # 撤消之前的所有操作
            if conn:
                conn.rollback()
            return False
        except ZeroDivisionError as e:
            logger.debug(e)
        finally:
            # 无论之前操作是否生效，此处必须提交事务。
            conn.commit()

    return wrapper

@DBCatchError
def checkLogin(name, pwd):
    # 实现登录验证
    cursor.execute('select count(*) as num from student where Sname=%s and Sage=%s', (name, pwd))
    res = cursor.fetchone()

    if res['num']>0:
        return True
    else:
        return False

#  分页函数:
# （页码-1）*条数 = 切片法中的起始索引，
#  页码*条数     = 切片法中的结束索引，_
def showPage(list1:{__getitem__},page:int=1,everyPage:int=5):
    return list1[(page-1)*everyPage:page*everyPage]