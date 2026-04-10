# SQL 优化 Agent

> 基于 Ollama 本地 LLM 的 SQL 性能优化对话系统
> 支持 Oracle / PostgreSQL / MySQL，内网安全部署

---

## 功能特性

- **AI 优化对话**：流式输出，支持多轮追问
- **自动拉取 Schema**：连接数据库后自动获取表结构、索引、行数统计
- **执行计划分析**：一键运行 EXPLAIN，作为 Prompt 上下文
- **多数据库支持**：Oracle（thin 模式无需客户端）/ PostgreSQL / MySQL
- **完全内网**：LLM 本地运行，数据不外传

---

## 快速开始

### 前置条件

| 软件 | 版本要求 |
|------|---------|
| Python | 3.9+ |
| Ollama | 最新版 |
| deepseek-r1:1.5b | 已拉取 |

### 1. 安装 Ollama 并拉取模型

```bash
# 参考 https://ollama.com 安装 Ollama
# 拉取模型（约 1.1GB）
ollama pull deepseek-r1:1.5b
```

### 2. 启动服务

**Linux / macOS**

```bash
chmod +x start.sh
./start.sh
```

**Windows**

双击 `start.bat` 或在命令行运行：
```bat
start.bat
```

### 3. 打开浏览器

访问 `http://localhost:8000`

---

## 使用说明

### 连接数据库（可选，但建议配置）

在左侧「数据库」标签配置连接信息，点击「测试连接」验证后「保存配置」。

> Oracle 使用 `python-oracledb` thin 模式，**无需安装 Oracle Instant Client**。
> DSN 格式：`host:port/service_name`

### 优化 SQL

1. 切换到「SQL 编辑」标签
2. 输入待优化的 SQL
3. 填写问题描述（可选）
4. 点击「⚡ 开始优化」

系统会自动：
- 解析 SQL 中的表名
- 拉取表结构和索引信息（已连接 DB 时）
- 运行 EXPLAIN 获取执行计划（已连接 DB 时）
- 将以上信息组装成 Prompt 发送给 LLM

### 多轮追问

优化完成后，在底部输入框继续提问：
- "如果数据量翻倍，还有其他优化方案吗？"
- "能用 CTE 改写吗？"
- "Oracle 19c 支持函数索引吗？怎么建？"

---

## 目录结构

```
sql-optimizer/
├── backend/
│   ├── app.py              # FastAPI 主服务
│   ├── db_service.py       # 数据库连接与 Schema 获取
│   ├── llm_service.py      # Ollama 流式调用
│   ├── prompt_builder.py   # Prompt 模板构建
│   └── requirements.txt
├── frontend/
│   └── index.html          # 单页前端（无需 Node.js）
├── start.sh                # Linux/macOS 启动脚本
├── start.bat               # Windows 启动脚本
└── README.md
```

---

## API 接口

| Method | Path | 说明 |
|--------|------|------|
| POST | `/api/connect` | 测试数据库连接 |
| POST | `/api/schema` | 获取表结构 |
| POST | `/api/explain` | 执行 EXPLAIN |
| POST | `/api/optimize` | 开始优化（SSE 流式） |
| POST | `/api/chat` | 多轮对话（SSE 流式） |
| DELETE | `/api/session/{id}` | 清空会话 |
| GET | `/api/models` | 获取 Ollama 模型列表 |

---

## 切换模型

服务启动后，在页面右上角下拉选择已安装的 Ollama 模型。
推荐代码能力更强的模型：

```bash
# 更好的效果（但需要更多显存）
ollama pull qwen2.5-coder:7b
ollama pull deepseek-coder-v2:16b
```

---

## 常见问题

**Q: Oracle 连接提示 DPI 错误？**
A: python-oracledb 默认使用 thin 模式，无需 Oracle 客户端。确认 host/port/service_name 正确。

**Q: EXPLAIN 失败？**
A: Oracle 需要 `plan_table` 存在（一般默认有）。EXPLAIN 只支持 SELECT / WITH 语句。

**Q: Ollama 超时？**
A: 1.5b 小模型响应快，但复杂 SQL 也可能需要 30-60 秒，等待即可。

**Q: 返回内容乱码？**
A: 确认数据库字符集和 Python 环境均为 UTF-8。

---

## 开发说明

后端基于 FastAPI + uvicorn，修改代码后重启服务即可。
无需 Node.js 或构建步骤，前端是纯 HTML 单页应用。

```bash
cd backend
source venv/bin/activate   # Windows: venv\Scripts\activate
python app.py
```

---

## License

MIT
