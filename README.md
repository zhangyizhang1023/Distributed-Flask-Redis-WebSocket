# Distributed-Flask-Redis-WebSocket

一个基于 **Flask + Redis + WebSocket + MySQL** 的多服务分布式 Web 架构 Demo，个人求职作品集项目。

项目把学生信息管理、新闻聚合、实时聊天拆分成多个独立进程，通过 Redis 做跨服务缓存、WebSocket 做异步实时通信、Supervisor 做进程守护，并用一键脚本拉起全部服务，演示了 Web 系统从单体到多服务拆分的核心思路。

---

## 系统架构

```
                        ┌──────────────┐
                        │    Client    │  浏览器
                        └──────┬───────┘
                               │ HTTP / WS
              ┌────────────────┼────────────────┐
              │                │                │
       ┌──────▼──────┐  ┌──────▼──────┐  ┌──────▼──────┐
       │  Flask App  │  │ HTTP Server │  │  WebSocket  │
       │   :5000     │  │   :8000     │  │   :8888     │
       │ 主业务/登录  │  │  新闻数据    │  │  实时聊天    │
       └──────┬──────┘  └──────┬──────┘  └──────┬──────┘
              │                │                │
              └────────┬───────┴────────────────┘
                       │
              ┌────────▼────────┐      ┌─────────────┐
              │  Redis :6379    │◄────►│  MySQL      │
              │  分布式缓存/会话  │      │  :3306      │
              └─────────────────┘      └─────────────┘
                       ▲
              ┌────────┴────────┐
              │  Supervisor     │  进程守护 :9001
              │  定时任务监听     │
              └─────────────────┘
```

---

## 核心服务

| 服务 | 端口 | 技术 | 职责 |
| --- | --- | --- | --- |
| 主业务服务 | 5000 | Flask | 登录/Session、学生与课程 CRUD、缓存读写、分页 |
| 新闻数据服务 | 8000 | Flask + BeautifulSoup | 爬取并聚合新闻，以 JSON 对外提供 |
| 实时通信服务 | 8888 | websockets + asyncio | 协程驱动的实时聊天、正则语义匹配 |
| 缓存层 | 6379 | Redis 连接池 | 跨服务共享缓存、Session 存储、Hash 结构 |
| 数据层 | 3306 | MySQL 连接池（DBUtils） | 持久化存储，带探活重连 |
| 进程管理 | 9001 | Supervisor + Waitress/Gevent | 多进程守护、生产部署 |

---

## 技术亮点

- **多服务拆分**：业务、新闻、聊天各自独立进程，可分别部署与扩展
- **两级存储架构**：MySQL 持久化 + Redis 缓存，缓存未命中回源数据库并回填，写操作主动失效缓存
- **连接池复用**：MySQL 用 `PooledDB`（含 `ping=1` 探活重连），Redis 用 `ConnectionPool`，避免频繁建连
- **异步实时通信**：WebSocket 服务端基于 `asyncio` 协程，支持多客户端并发；独立取连接避免共用 cursor 的并发问题
- **生产部署方案**：`start_server.py` 用 Waitress + Gevent 猴子补丁提升并发，`supervisor/*.ini` 实现进程守护与自动重启
- **一键启动**：`start_all.bat` 自动检测端口、按序拉起 Redis → 新闻服务 → WebSocket → Flask

---

## 目录结构

```
project_src/          # 核心源码（原 项目原码/）
├── app.py            # Flask 主业务入口
├── http_server.py    # 新闻数据服务
├── websocket_server.py # 实时聊天服务
├── mysql_pool.py     # MySQL 连接池
├── redis_pool.py     # Redis 连接池
├── redis_listen*.py  # 缓存定时同步任务
├── start_server.py   # Waitress + Gevent 生产启动
└── ...
templates/            # Jinja2 页面模板
static/               # CSS 与图片
supervisor/           # Supervisor 进程配置
start_all.bat         # Windows 一键启动脚本
```

---

## 运行方式

1. 安装依赖：`pip install flask pymysql dbutils redis gevent waitress websockets beautifulsoup4`
2. 启动 MySQL 并建立 `student` / `course` / `news` 表
3. 启动 Redis（默认 6379）
4. Windows 下双击 `start_all.bat` 一键拉起全部服务
5. 浏览器访问 `http://127.0.0.1:5000`

> **安全说明**：源码中数据库连接参数为本地开发环境示例。实际部署请改为环境变量注入，不要将真实账号密码提交到仓库。
