import requests
from bs4 import BeautifulSoup
from mysql_pool import db_insert

def crawl_news():
    url = "https://www.sina.com.cn/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://www.sina.com.cn/"
    }
    # 请求网页
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        resp.raise_for_status()
        resp.encoding = resp.apparent_encoding
        html = resp.text
    except Exception as e:
        print(f"❌网页请求失败：{e}")
        return

    soup = BeautifulSoup(html, "html.parser")
    news_item_list = []

    # --------真实解析新浪首页新闻链接--------
    # 筛选a标签，过滤有效新闻链接
    for a_tag in soup.find_all("a"):
        title = a_tag.get_text(strip=True)
        link = a_tag.get("href")
        # 过滤条件：标题不为空，链接以http开头，过滤空链接、锚点
        if title and link and link.startswith("http"):
            news_item_list.append({
                "title": title,
                "content": "",   # 首页拿不到正文，content为空；如需正文需要再访问link页面
                "url": link
            })
    # 去重：同一个url不要重复入库
    seen_url = set()
    temp_list = []
    for n in news_item_list:
        if n["url"] not in seen_url:
            seen_url.add(n["url"])
            temp_list.append(n)
    news_item_list = temp_list
    print(f"🔍解析获取新闻数量：{len(news_item_list)}")

    # --------循环写入mysql news表--------
    insert_sql = "INSERT INTO news(title,content,url) VALUES(%s,%s,%s)"
    for item in news_item_list:
        print(f"\n准备入库：title={item['title']}, url={item['url']}")
        params = (item["title"], item["content"], item["url"])
        try:
            affect_rows = db_insert(insert_sql, params)
            print(f"✅入库成功，影响行数：{affect_rows}")
        except Exception as err:
            print(f"❌入库失败：{err}")


if __name__ == '__main__':
    # 数据库连通性测试
    print("=====http_client本地数据库测试====")
    test_sql = "INSERT INTO news(title,content,url) VALUES(%s,%s,%s)"
    test_params = ("http_client测试标题", "http_client测试内容", "https://test-http.com")
    ret = db_insert(test_sql, test_params)
    print(f"http_client测试插入行数：{ret}")

    print("\n=====开始执行爬虫=====")
    crawl_news()