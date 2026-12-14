# 安装websockets：pip install websockets
# 引入websockets
import websockets
# 引入异步模块,实现协程的功能。
import asyncio

# 引入正则表达式模块 RE库
import re

# 引入数据库连接池
from mysql_pool import *
'''
python 实现websocket应用的主要原理依赖的异步，在定义函数时，
可以调用async构成异步编程的核心语法。
await是用来实现异步等待的关键字，在执行一些函数或是对象时，
通过await可以实现异步任务。
'''
# 定义一个协程类型的功能函数，用来接收和处理客户端的数据
async def echo(websocket):
    # 在服务端输出入提示词
    print('用户端已连接')
    # 通过try测试的方式验证传入的websocket是否有效，是否有用户连接入
    try:
        # 通过协程实现多用户信息验证
        async for message in websocket:
            print(f'客户端：{message}')
            # 给客户端回消息
            # respone = f'服务端：收到您发的{message}'
            user_recv = ''

            # 用正则表达式定义匹配规则，用来检测客户端传过来的信息
            # 筛选用户信息中是否包含：XXX在吗？
            # .*? 表示匹配任意字符
            # ()是表示如果筛选到数据，将括号中信息提取出来
            # .*?在吗？ 表示将：XXX在吗？ 一整句都提取出来
            info_check = '(.*?)在吗'
            # 将正则表达式转成re所能识别的格式
            re_txt = re.compile(info_check)
            # 通过re_txt来解析message的信息是否符合条件
            username = re_txt.findall(message)
            print(username)
            if len(username)>0:
                username = username[0]
                # 在数据库查找是否有此用户（数据表实际列名为 Sname，通过别名让 res['stu_name'] 可用）
                # 改为每次从连接池独立取连接查询，避免多个客户端并发共用同一个全局 cursor
                rows = db_query("select Sno as id, Sname as stu_name, Ssex as sex, Sage as age from student where Sname=%s",(username,))
                res = rows[0] if rows else None
                if res is not None:
                    user_recv = f'{res["stu_name"]}在家，您找他有什么事？'
                else:
                    user_recv = '您所找的人不存在'
            else:
                # 重新定义规则
                # 筛选客户端信息中是否包含：有没有钱，借钱之类的话
                info_check = '.*?有.*?钱.*?|.*?借.*?钱.*?'
                # 将正则表达式转成re所能识别的格式
                re_txt = re.compile(info_check)
                # 通过re_txt来解析message的信息是否符合条件
                username = re_txt.findall(message)
                if len(username) > 0:
                    user_recv = '您拨打的电话已关机'
                else:
                    user_recv = 'ok'
            await websocket.send(user_recv)
    except Exception:
        # 不要用裸 except 吞掉异常，否则出错时客户端只会看到"连接断开"，无从排查
        import traceback
        print('客户端连接异常：')
        traceback.print_exc()

# 定义服务端地址和端口：
host = 'localhost'
port = 8888

# 定义服务端运行的主函数
async def main():
    async with websockets.serve(echo,host=host,port=port):
        print(f'服务端地址：ws://{host}：{port}')
        # 通过异步模块执行websockets服务，Future()表示永久执行。
        await asyncio.Future()

# 开始执行服务
if __name__ =="__main__":
    # 通过asyncio来执行主函数main()
    asyncio.run(main())