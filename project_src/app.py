'''
Flask
Flask是一个使用Python编写的轻量级Web应用框架，
是仅次于django国内最通用的两大Web应用框架之一，
相比django，Flask更简单便捷，适应用于初学者，
它旨在快速开发小型应用，但也适用于构建更复杂的应用。

安装：pip install flask
'''
# 引入Flask框架
# 引入flask框架中的request
# 引入redirect
# 引入render_template模块，用于将HTML网页渲染到前端。
# 引入render_template之后，在项目根目录创建两个文件夹：templates，static
# templates:是用来放HTML网页的,网页中的首页的命名：index.html   default.html
# static: 是用来放静态资源的
# 将HTML网页模板放入templates。
# 引入session模块
from flask import Flask,request,redirect,render_template,session
# 直连数据库的实例=======================
# 引入数据库文件
# import mysql_db
# # 创建一个游标对象
# cursor = mysql_db.cursor
# from mysql_db import *
# 直连数据库的实例=======================

# 数据库连接池的实例=======================
from mysql_pool import *
import json
import os

# 创建对象
# app.py 在 项目原码/ 子目录，而 templates/、static/ 在上级 python_demo/ 根目录
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
app = Flask(__name__,
            static_url_path='/',
            template_folder=os.path.join(_PROJECT_ROOT, 'templates'),
            static_folder=os.path.join(_PROJECT_ROOT, 'static'))

# 设置session的加密设置，信息可以自己设定
app.secret_key='abcd'

# 定义一个全局变量
school_name = '指针2509&2511&2512暑期集训'
# 定义一个字典类型
school_info = {
    'school_name':'指针科技',
    'address':'总部大厦B座',
    'tel':'138XXXXXXX'
}

# 引入redis连接池
from redis_pool import *

# 设置路由显示信息
# 路由：指URL网址的地址层次，默认首页/
@app.route('/')
def hello():
    # 在首页中调用搜索网页模板
    # 向模板中传参数

    # 从数据库连接池中读取数据（按学号降序取最新5条）
    cursor.execute('select Sno as id, Sname as stu_name, Ssex as sex, Sage as age from student order by Sno desc limit 5')
    # 从数据集中取前五条数据
    res = cursor.fetchall()
    # print(res)

    # 从缓存中读取数据

    # 从数据库中读取所有数据逐条写入缓存，并从缓存中读出来=====================
    keys = redis_client.keys('stu_info:*')
    # 判断keys的长度，如果为0，则表示没有数据
    if len(keys) == 0:
        # 从数据库中读取所有信息，存到redis里面
        cursor.execute('select Sno as id, Sname as stu_name, Ssex as sex, Sage as age from student order by Sno desc limit 5')
        res = cursor.fetchall()

        # 通过循环将数据读出来，以字符串类型逐条存入缓入
        for row in res:
            # 定义一个变量名的键值，用来做（伪）列表主键
            key = f'stu_info:{row["id"]}'
            # 定义变量值，将字典类型数据转成json
            value = json.dumps(row)
            # 将键和值以字符串变量的形式存入缓存
            redis_client.set(key, value)

        # 在这里从缓存重新读取数据
        keys = redis_client.keys('stu_info:*')
        print('从数据库中来')
    else:
        print('从缓存中来')
    # 从缓存中将指定多行数据取出来==============================
    # 定义一个学生列表变量
    stu_list = []
    for key_i in keys:
        # 通过变量名key_i取出变量的值（json类型的）
        value = redis_client.get(key_i)
        # 将json类型转成原来的类型
        value = json.loads(value)

        # 将值存入到指定的列表变量中，组成新的列表数据（跟从数据库中取出的一样）
        stu_list.append(value)

    # stu_list就可以应用到项目中了。
    # print(stu_list)
    # 从缓存中将指定多行数据取出来==============================

    return render_template('index.html',school_name=school_name,stu_info=res,stu_list=stu_list)

@app.route('/aboutus')
def aboutus():
    # 在首页中调用搜索网页模板
    # 向模板中传参数
    # 多个参数中间用逗号隔开
    about_info = '关于我们'
    # 字典类型数据传值
    # 1、拆解字典
    # return render_template('about.html',school_name=school_info['name'],address=school_info['address'],tel=school_info['tel'])
    # 2、解包：
    # 3、在模板中使用for循环

    # 定义一个用户字典变量
    user_info ={}

    if session.get('user') is not None:
        # 通过session中的user从redis中读取用户信息
        stu_name = redis_client.hget(session.get('user'),'stu_name').decode('utf-8')
        sex = redis_client.hget(session.get('user'), 'sex').decode('utf-8')
        age = redis_client.hget(session.get('user'), 'age').decode('utf-8')
        user_info ={
            'stu_name':stu_name,
            'sex':sex,
            'age':age
        }
    # 从数据库读取已有课程
    cursor.execute('select Cno, Cname, Cpno, Credit from course order by Cno asc')
    course_list = cursor.fetchall()
    return render_template('about.html',school=school_info,user_info=user_info,course_list=course_list,**school_info)

# 用户登录
@app.route('/login')
def login():
    # 判断登录状态，取session值，如果不为空，则直接跳转
    if session.get('user') is not None:
        return redirect('/aboutus')
    else:
        return render_template('login.html',school_name=school_name)

# 验证登录
# 接收Post传值，在路由地址后面加,methods=['POST']
@app.route('/rev_post',methods=['POST'])
def rev_post():
    # 接收post值，用的是request.form['参数值']
    name = request.form['name']
    pwd = request.form['pwd']

    # 调用登录验证函数
    import checkFunc
    res = checkFunc.checkLogin(name,pwd)

    '''
    缓存：临时存储的信息，用来记录系统应用时需要记录的一些临时信息。
    1、session: 当网页打开时，可以记录的信息，如果网页关闭，信息自动清除。
    2、cookie: 存储在浏览器本地，可以设置有效期，只要记录不删除不过期，则一直有效。
    3、redis: 缓存数据库的一种，用来存储临时数据，可以实现网络共享。
    '''

    # 开始调用session
    if res:
        # 登录成功，将信息存入session
        session['user'] = name
        session['pwd'] = pwd

        # 获取session值
        username = session.get('user')
        # return '登录成功'
        # 直接跳转到首页
        # return redirect('/')
        # alert() javascript弹出框
        # location.href 在当前页跳转到指定的页。

        # 从数据库读取用户信息存入redis
        cursor.execute('select Sno as id, Sname as stu_name, Ssex as sex, Sage as age from student where Sname=%s and Sage=%s', (name, pwd))
        res = cursor.fetchone()
        # 用哈希（字典类型）存储用户数据
        # redis_client.hset('张一二', mapping=res)
        redis_client.hset(res['stu_name'], mapping=res)


        return f'<script>alert("欢迎：{username}，登录成功");location.href="/aboutus";</script>'
    else:
        return '<script>alert("账号密码错误,请重新登录");location.href="/login";</script>'

# 退出登录
@app.route('/login_out')
def login_out():
    # 删除缓存中的对应数据
    redis_client.delete(session.get('user'))
    # 清除所有缓存
    session.clear()
    return redirect('/aboutus')


# 录入学生信息
@app.route('/add_student')
def add_student():
    # 判断登录状态，取session值，如果为空，跳回到登录
    if session.get('user') is None:
        return '<script>alert("登录信息为空,请重新登录");location.href="/login";</script>'
    else:
        return render_template('add_student.html',school_name=school_name)

# 保存学生信息
@app.route('/save_student',methods=['POST'])
def save_student():
    # 接收学生信息
    stu_name = request.form['Sname']
    sex = request.form['Ssex']
    age = request.form['Sage']
    # 验证数据表中是否有相同信息
    cursor.execute('select Sno as id, Sname as stu_name, Ssex as sex, Sage as age from student where Sname=%s and Ssex=%s and Sage=%s',(stu_name,sex,age))
    res = cursor.fetchone()
    # 如果查询结果不为空，则返回录入页面。
    if res is not None:
        return '<script>alert("学生信息已存在，请重新录入");location.href="/add_student";</script>'
    else:
        try:
            # 自动生成学号：取当前最大Sno+1
            cursor.execute('select max(cast(Sno as unsigned)) as max_id from student')
            max_id = cursor.fetchone()['max_id']
            new_sno = str(max_id + 1) if max_id else '21001'
            cursor.execute('insert into student(Sno,Sname,Ssex,Sage)values(%s,%s,%s,%s)',(new_sno,stu_name,sex,age))
            # 更新缓存
            keys = redis_client.keys('stu_info:*')
            if len(keys)>0:
                redis_client.delete(*keys)

            # 重新读取数据写入缓存
            cursor.execute('select Sno as id, Sname as stu_name, Ssex as sex, Sage as age from student order by Sno desc limit 5')
            res = cursor.fetchall()

            # 通过循环将数据读出来，以字符串类型逐条存入缓入
            for row in res:
                # 定义一个变量名的键值，用来做（伪）列表主键
                key = f'stu_info:{row["id"]}'
                # 定义变量值，将字典类型数据转成json
                value = json.dumps(row)
                # 将键和值以字符串变量的形式存入缓存
                redis_client.set(key, value)
            # 更新缓存之后，跳转到首页，查看结果
            return '<script>alert("添加成功");location.href="/";</script>'
        except pymysql.MySQLError as e:
            print(e)
            return '<script>alert("信息录入失败，请重新录入");location.href="/add_student";</script>'


# 课程展示页面
@app.route('/news_list')
def course_list():
    # 从缓存中读取数据

    # 从数据库中读取所有数据逐条写入缓存，并从缓存中读出来=====================
    keys = redis_client.keys('course_info:*')
    # 判断keys的长度，如果为0，则表示没有数据
    if len(keys) == 0:
        # 从数据库中读取所有信息，存到redis里面
        cursor.execute('select Cid,Cname from course order by Cid desc limit 5')
        res = cursor.fetchall()

        # 通过循环将数据读出来，以字符串类型逐条存入缓入
        for row in res:
            # 定义一个变量名的键值，用来做（伪）列表主键
            key = f'course_info:{row["id"]}'
            # 定义变量值，将字典类型数据转成json
            value = json.dumps(row)
            # 将键和值以字符串变量的形式存入缓存
            redis_client.set(key, value)

        # 在这里从缓存重新读取数据
        keys = redis_client.keys('course_info:*')
        print('从数据库中来')
    else:
        print('从缓存中来')
    # 从缓存中将指定多行数据取出来==============================
    # 定义一个课程列表变量
    news_list = []
    for key_i in keys:
        # 通过变量名key_i取出变量的值（json类型的）
        value = redis_client.get(key_i)
        # 将json类型转成原来的类型
        value = json.loads(value)

        # 将值存入到指定的列表变量中，组成新的列表数据（跟从数据库中取出的一样）
        news_list.append(value)

    return render_template('course_list.html',course_list=course_list)

# 录入课程信息
@app.route('/add_course')
def add_course():
    # 判断登录状态，取session值，如果为空，跳回到登录
    if session.get('user') is None:
        return '<script>alert("课程信息为空,请重新录入");location.href="/login";</script>'
    else:
        return render_template('add_course.html',school_name=school_name)

@app.route('/save_course',methods=['POST'])
def save_course():
    # 接收课程信息
    Cno = request.form['Cno']
    Cname = request.form['Cname']
    # 验证数据表中是否有相同信息
    cursor.execute('select Cno as id, Cname as course_name from course where Cno=%s and Cname=%s',(Cno,Cname))
    res = cursor.fetchone()
    # 如果查询结果不为空，则返回录入页面。
    if res is not None:
        return '<script>alert("课程信息已存在，请重新录入");location.href="/add_course";</script>'
    else:
        try:

            cursor.execute('select max(cast(Cno as unsigned)) as max_id from course')
            max_id = cursor.fetchone()['max_id']
            new_sno = str(max_id + 1) if max_id else '21001'
            cursor.execute('insert into course(Cno,Cname)values(%s,%s)',(Cno,Cname))
            conn.commit()
            # 更新缓存
            keys = redis_client.keys('course_info:*')
            if len(keys)>0:
                redis_client.delete(*keys)

            # 重新读取数据写入缓存
            cursor.execute('select Cno as id, Cname as course_name from course order by Cno desc limit 5')
            res = cursor.fetchall()

            # 通过循环将数据读出来，以字符串类型逐条存入缓入
            for row in res:
                # 定义一个变量名的键值，用来做（伪）列表主键
                key = f'course_info:{row["id"]}'
                # 定义变量值，将字典类型数据转成json
                value = json.dumps(row)
                # 将键和值以字符串变量的形式存入缓存
                redis_client.set(key, value)
            # 更新缓存之后，跳转到首页，查看结果
            return '<script>alert("添加成功");location.href="/";</script>'
        except pymysql.MySQLError as e:
            print(e)
            return '<script>alert("信息录入失败，请重新录入");location.href="/add_course";</script>'

@app.route('/edit_course/<id>')
def edit_course(id):
    if id is not None and id.isdigit():
        id = int(id)
        # 根据ID查询相关内容
        cursor.execute('select * from course where id=%s',(id))
        course_info = cursor.fetchone()
        return render_template('edit_course.html',course_info=course_info,school_name=school_name)
    else:
        return '<script>alert("参数错误");location.href="/course_list";</script>'

# 保存修改后的新闻信息
@app.route('/save_edit_course',methods=['POST'])
def save_edit_course():
    # 接收新闻信息
    id = request.form['Cid']
    title = request.form['Cname']
    try:
        cursor.execute('update course set Cid=%s , Cname=%s where Cid=%s',(Cid,Cname))
        conn.commit()
        # 更新缓存
        keys = redis_client.keys('course_info:*')
        if len(keys)>0:
            redis_client.delete(*keys)

        # 重新读取数据写入缓存
        cursor.execute('select Cid,Cname from course order by id desc limit 5')
        res = cursor.fetchall()

        # 通过循环将数据读出来，以字符串类型逐条存入缓入
        for row in res:
            # 定义一个变量名的键值，用来做（伪）列表主键
            key = f'course_info:{row["id"]}'
            # 定义变量值，将字典类型数据转成json
            value = json.dumps(row)
            # 将键和值以字符串变量的形式存入缓存
            redis_client.set(key, value)
        # 更新缓存之后，跳转到首页，查看结果
        return '<script>alert("修改成功");location.href="/course_list";</script>'
    except pymysql.MySQLError as e:
        print(e)
        return '<script>alert("参数错误");location.href="/course_list";</script>'

# post传值
@app.route('/search')
def search():
    return render_template('search_get.html',school_name=school_name)


'''
网址传参：
get传值：
1、明文传值：http://127.0.0.1:5000/?name=tom
2、伪静态传值：http://127.0.0.1:5000/tom   *************
post传值:
隐式传值，所传参数在URL网址不会有体现，这样更安全。

用途：
1、post:带有安全性的数据传递要用post，注册、登录、验证码之类。
2、get: 带有网址标识性的信息，要用get的传值
'''
# 定义第二个页：明文传值
@app.route('/get_name')
def get_name():
    # request.args.get('name','备用值') 备用值是当get获取None值时，显示此值。
    name = request.args.get('name','张一二')

    cursor.execute('select Sno as id, Sname as stu_name, Ssex as sex, Sage as age from student where Sname = %s',(name))
    res = cursor.fetchone()
    if res is not None:
        txt = '姓名：'+res['stu_name']+'  '+'性别：'+res['sex']
        return txt
    else:
        return '用户不存在'

# 定义第二个页：伪静态
@app.route('/show_name/<name>/<age>')
def show_name(name,age):
    if name =='tom':
        return f'name:{name},age:{age}'
    else:
        # 网址跳转 ******************
        return redirect('http://baidu.com')

@app.route('/sina_news')
def sina_news():
    # keys = redis_client.keys('sina_info:*')
    # redis_client.delete(*keys)
    # 获取新浪新闻的数据=============================================
    # 从http接口中读取所有数据逐条写入缓存=====================
    keys=redis_client.keys('sina_info:*')
    # 判断keys的长度，如果为0，则表示没有数据
    if len(keys)==0:
        # 引入urllib.request 可以获取指定网址中的源代码
        import urllib.request
        # 通过urllib.request获取指定网址中的源码
        html_code = urllib.request.urlopen('http://127.0.0.1:8000/')
        # 通过json.load(html_code)将源码通过json转成原类型
        sina_list=json.load(html_code)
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

        # 在这里从缓存重新读取数据
        keys=redis_client.keys('sina_info:*')
        print('从http接口中获取数据')
    else:
        print('从缓存中获取数据')
    # 获取新浪新闻的数据=============================================

    # 从缓存中将指定多行数据取出来==============================
    # 定义一个学生列表变量
    news_total_list=[]
    for key_i in keys:
        # 通过变量名key_i取出变量的值（json类型的）
        value = redis_client.get(key_i)
        # 将json类型转成原来的类型
        value = json.loads(value)
        # 将值存入到指定的列表变量中，组成新的列表数据（跟从数据库中取出的一样）
        news_total_list.append(value)
    # 从缓存中将指定多行数据取出来==============================
    import checkFunc

    # 通过分页方式展示数据===========================================
    # 接收外部的传进来的页码
    # request.args.get('name','备用值') 备用值是当get获取None值时，显示此值。
    # 定义当前页码的变量
    page=int( request.args.get('page',1) )
    # 定义每页显示的条数
    everyPage = 10
    import math
    totalPage = math.ceil(len(news_total_list)/everyPage)

    # 定义翻页的HTML代码
    pre_page='上一页'
    next_page='下一页'
    # 此处的page为字符串类型记得要事先转成int
    if page>1:
        pre_page=f'<a href="/sina_news?page={page-1}">上一页</a>'
    if page<totalPage:
        next_page=f'<a href="/sina_news?page={page+1}">下一页</a>'

    # 通过分页函数获取当前应该显示的数据
    page_news_list=checkFunc.showPage(news_total_list,page,everyPage)

    return render_template('sina_news.html',school_name=school_name,news_list=page_news_list,pre_page=pre_page,next_page=next_page)

@app.route('/websocket')
def websocket():
    return render_template('websocket.html')

# 启动项目
if __name__=='__main__':
    # 默认地址：127.0.0.1:5000
    app.run(
        # 按WIN + R：cmd
        # 输入：ipconfig 查本机IP地址
        # host='192.168.6.79',
        # port=5000
    )
