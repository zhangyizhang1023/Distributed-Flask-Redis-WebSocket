# 引入redis模块,安装模块：pip install redis==5  指定安装redis5,现在最新是redis6
# 直连数据库
import redis

# 创建连接
redis_client = redis.StrictRedis(
    # 必填项
    host='127.0.0.1',
    port=6379,
    db = 0, # 连默认数据库

    # 非必填项
    # 设置密码
    # password='you_pasword'
)

# 提取数据库中的值
# redis_client.set('test','abc')
# print(redis_client.get('test'))
