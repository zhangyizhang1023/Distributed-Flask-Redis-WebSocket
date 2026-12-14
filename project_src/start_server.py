'''
基于 Waitress(Gevent) 和 Supervisor 部署生产环境
'''
# 安装gevent   : pip install gevent
# 安装waitress : pip install waitress

# 引入gevent
import gevent
# 引入猴子补丁
from gevent import monkey
monkey.patch_all()

# 引入waitress
from waitress import serve

# 引入主项目app.py文件中的app对象变量
from app import app

if __name__=='__main__':

    serve(
        app,
        host='localhost',
        port=8000,

        # 设置配置信息
        threads= 4, # 设置线程数
        channel_timeout = 30,
        cleanup_interval = 30,
        _quiet = True
    )