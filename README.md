# 服务器监控与自动告警系统

基于 Python + FastAPI + MySQL 的轻量级服务器资源监控平台，支持实时采集 CPU、内存、磁盘、网络指标，自动触发阈值告警，并通过 Web 界面展示实时仪表盘与告警历史。

---

## 项目截图

> 启动后访问 `http://localhost:8000` 查看实时仪表盘，`http://localhost:8000/alerts` 查看告警记录。

---

## 功能特性

- **实时采集**：每 30 秒自动采集一次 CPU、内存、磁盘、网络收发速率
- **自动告警**：超过配置阈值立即生成告警记录，恢复后自动标记为已解决
- **Web 仪表盘**：4 个仪表盘图 + 2 条趋势折线图，每 5 秒刷新一次
- **告警管理**：支持按状态筛选（活跃 / 已恢复），支持手动标记恢复
- **REST API**：完整的 JSON API，附带 Swagger 文档（`/docs`）
- **Docker 支持**：一键 `docker compose up` 部署

---

## 技术栈

| 层级 | 技术 |
|------|------|
| Web 框架 | FastAPI 0.115 + Uvicorn |
| 数据库 | MySQL 8.0 + SQLAlchemy 2.0（异步） |
| 指标采集 | psutil 6.1 |
| 定时任务 | APScheduler 3.10 |
| 前端 | Bootstrap 5.3 + ECharts 5.5 |
| 配置管理 | pydantic-settings + python-dotenv |
| 部署 | Docker + Docker Compose |

---

## 项目结构

```
服务器监控告警系统/
├── app/
│   ├── main.py              # FastAPI 入口，lifespan 管理启动/关闭
│   ├── config.py            # 配置项（阈值、数据库地址等）
│   ├── database.py          # 异步数据库引擎与会话工厂
│   ├── models/
│   │   ├── metric.py        # system_metrics 表 ORM 模型
│   │   └── alert.py         # alerts 表 ORM 模型
│   ├── schemas/
│   │   ├── metric.py        # 指标数据的 Pydantic 序列化模型
│   │   └── alert.py         # 告警数据的 Pydantic 序列化模型
│   ├── api/
│   │   ├── metrics.py       # 指标相关 API 路由
│   │   └── alerts.py        # 告警相关 API 路由
│   ├── services/
│   │   ├── collector.py     # psutil 指标采集逻辑
│   │   ├── scheduler.py     # APScheduler 定时采集任务
│   │   └── alert_service.py # 告警阈值判断与自动恢复逻辑
│   ├── templates/
│   │   ├── base.html        # 页面公共布局（导航栏）
│   │   ├── dashboard.html   # 实时仪表盘页
│   │   └── alerts.html      # 告警历史页
│   └── static/
│       ├── css/style.css    # 自定义样式
│       └── js/dashboard.js  # 仪表盘图表与自动刷新逻辑
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example             # 配置模板
└── start.bat                # Windows 快速启动脚本
```

---

## 快速开始

### 方式一：本地运行

**环境要求**：Python 3.10+、MySQL 8.0

**第一步：创建数据库**

```sql
CREATE DATABASE monitor_db CHARACTER SET utf8mb4;
```

**第二步：配置环境变量**

```bash
copy .env.example .env
```

打开 `.env`，修改数据库连接信息：

```
DATABASE_URL=mysql+aiomysql://root:你的密码@localhost:3306/monitor_db
```

**第三步：安装依赖并启动**

```bash
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

或直接双击 `start.bat`。

**访问地址**

| 页面 | 地址 |
|------|------|
| 实时仪表盘 | http://localhost:8000 |
| 告警记录 | http://localhost:8000/alerts |
| API 文档 | http://localhost:8000/docs |

---

### 方式二：Docker Compose

```bash
docker compose up -d
```

默认访问 `http://localhost:8000`，数据持久化在 Docker Volume 中。

---

## 配置说明

所有配置项均通过 `.env` 文件管理，支持热加载：

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| `DATABASE_URL` | — | MySQL 连接字符串（必填） |
| `COLLECT_INTERVAL` | `30` | 采集间隔（秒） |
| `CPU_WARN_THRESHOLD` | `70` | CPU 警告阈值（%） |
| `CPU_CRIT_THRESHOLD` | `90` | CPU 严重阈值（%） |
| `MEM_WARN_THRESHOLD` | `80` | 内存警告阈值（%） |
| `MEM_CRIT_THRESHOLD` | `95` | 内存严重阈值（%） |
| `DISK_WARN_THRESHOLD` | `85` | 磁盘警告阈值（%） |
| `DISK_CRIT_THRESHOLD` | `95` | 磁盘严重阈值（%） |
| `DEBUG` | `false` | 开启后打印 SQL 语句 |

---

## API 接口文档

### 指标接口

#### 获取最新指标
```
GET /api/metrics/latest
```

响应示例：
```json
{
  "id": 1,
  "collected_at": "2026-05-13T04:31:06",
  "cpu_percent": 6.9,
  "mem_total": 16962281472,
  "mem_used": 15225577472,
  "mem_percent": 89.8,
  "disk_total": 156161273856,
  "disk_used": 152775987200,
  "disk_percent": 97.8,
  "net_bytes_sent": 601100064,
  "net_bytes_recv": 4149523543,
  "net_sent_speed": 1024.5,
  "net_recv_speed": 2048.3
}
```

#### 获取历史记录
```
GET /api/metrics/history?minutes=60
```

| 参数 | 类型 | 默认 | 说明 |
|------|------|------|------|
| `minutes` | int | 60 | 查询最近 N 分钟，范围 1~1440 |

#### 获取统计摘要
```
GET /api/metrics/summary?minutes=60
```

响应示例：
```json
{
  "avg_cpu": 11.0,
  "max_cpu": 15.1,
  "avg_mem": 89.7,
  "max_mem": 89.8,
  "avg_disk": 97.8,
  "max_disk": 97.8,
  "count": 2
}
```

---

### 告警接口

#### 获取告警列表
```
GET /api/alerts?status=triggered&limit=50
```

| 参数 | 类型 | 默认 | 说明 |
|------|------|------|------|
| `status` | string | 全部 | `triggered`（活跃）或 `resolved`（已恢复） |
| `limit` | int | 50 | 返回条数上限，范围 1~200 |

响应示例：
```json
[
  {
    "id": 2,
    "metric_type": "disk",
    "severity": "critical",
    "threshold": 95.0,
    "current_value": 97.8,
    "message": "磁盘 使用率 97.8% 超过严重阈值 95.0%",
    "status": "triggered",
    "triggered_at": "2026-05-13T04:31:06",
    "resolved_at": null
  }
]
```

#### 手动恢复告警
```
POST /api/alerts/{id}/resolve
```

将指定告警标记为已恢复，并记录恢复时间。

---

## 告警逻辑说明

系统在每次采集后自动执行阈值检查，规则如下：

```
当前值 ≥ 阈值  且  该指标无未恢复告警  →  新建告警
当前值 < 阈值  且  存在未恢复告警      →  自动标记为已恢复
```

同一指标的 warning 和 critical 告警独立判断，互不影响。重复触发时不会产生重复记录，直到上一条恢复后才会新建。

---

## 数据库表结构

### system_metrics（指标记录表）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | BIGINT PK | 自增主键 |
| collected_at | DATETIME | 采集时间（索引） |
| cpu_percent | FLOAT | CPU 使用率 |
| mem_total / mem_used / mem_percent | BIGINT / FLOAT | 内存总量、已用、百分比 |
| disk_total / disk_used / disk_percent | BIGINT / FLOAT | 磁盘总量、已用、百分比 |
| net_bytes_sent / net_bytes_recv | BIGINT | 累计收发字节数 |
| net_sent_speed / net_recv_speed | FLOAT | 实时收发速率（bytes/s） |

### alerts（告警记录表）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT PK | 自增主键 |
| metric_type | ENUM | `cpu` / `memory` / `disk` |
| severity | ENUM | `warning` / `critical` |
| threshold | FLOAT | 触发时的阈值配置 |
| current_value | FLOAT | 触发时的实际值 |
| message | VARCHAR(500) | 告警描述信息 |
| status | ENUM | `triggered` / `resolved` |
| triggered_at | DATETIME | 触发时间（索引） |
| resolved_at | DATETIME | 恢复时间（可为空） |

---

## 运营商技术岗相关知识点

本项目涵盖以下在运营商技术岗面试中常见的考察点：

**Linux 监控原理**
- psutil 通过读取 `/proc/stat`、`/proc/meminfo`、`/proc/diskstats`、`/proc/net/dev` 等内核虚拟文件获取系统指标，无需 root 权限
- CPU 使用率 = (用户态+系统态时间) / 总 CPU 时间，需要两次采样取差值

**为什么要定时采集而不是实时推送**
- 服务器资源有限，轮询间隔可根据业务需要灵活调整
- 持久化到数据库便于历史分析、容量规划、故障回溯

**数据库优化思路**
- `collected_at` 字段建立索引，时间范围查询从全表扫描降至索引扫描
- 生产环境可按月分表，或使用时序数据库（如 InfluxDB）替代 MySQL

**多服务器场景扩展思路**
- 在每台被监控机器上部署轻量级 Agent（仅含 collector.py），统一上报到中心服务
- 中心服务增加 `host_id` 字段区分来源，仪表盘增加主机选择器
