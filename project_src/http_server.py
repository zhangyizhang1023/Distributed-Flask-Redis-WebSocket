from flask import Flask
import json
app = Flask(__name__)

# 引入urllib.request,用来读取网址
import urllib.request
# 引入bs4 用来解析源码，把读取的源码转成HTML
# 安装bs4：pip install bs4
from bs4 import BeautifulSoup

@app.route('/')
def hello():
    url = 'https://www.sina.com.cn/'
    # 通过urllib.request读取网址中的源码（字符串）
    html_code = urllib.request.urlopen(url)
    # 将读取的源码转成HTML格式
    # 使用 Python 内置 html.parser，无需额外安装 lxml
    bs4_info = BeautifulSoup( html_code  , 'html.parser' )
    # bs4_info.select(CSS规则)可以获取指定CSS样式所对应的标签里面内容
    title_info = bs4_info.select('.list-a li a')

    # 定义一个新闻列表
    news_list = []
    for i in title_info:
        # 获取a标签中的文本
        title = i.text
        # 获取a标签中的href
        title_url = i.get('href')
        # 只取标题长度为6字以上的
        if len(title)>=6:
            news_list.append(
                {
                    'title':title,
                    'href':title_url
                }
            )

    # 将新闻列表全部返回（不限制条数，可翻更多页）
    show_news_list = news_list

    return json.dumps(show_news_list)



if __name__=='__main__':
    app.run(
        port=8000
    )