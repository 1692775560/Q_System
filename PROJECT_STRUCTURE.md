# 📁 QSystem 项目结构

```
QSystem/
│
├── 📄 README.md                 # 完整的项目文档（超详细）
├── 📄 PROJECT_STRUCTURE.md      # 本文件 - 项目结构说明
├── 📄 requirements.txt          # Python 依赖包
├── 📄 .gitignore               # Git 忽略文件
│
├── ⚙️ config.py                 # 系统配置文件（API Key 等）
├── 🚀 app.py                    # Flask 主程序（后端 API）
├── 💾 database.py               # SQLite 数据库操作
├── 📊 market_data.py            # Gate.io 市场数据获取
├── 🤖 trading_engine.py         # AI 交易引擎
├── 💹 gate_trading.py           # Gate.io API 封装
│
├── 📁 templates/                # HTML 模板
│   └── index.html              # Web 界面主页
│
├── 📁 static/                   # 静态资源
│   ├── style.css               # 界面样式
│   └── app.js                  # 前端逻辑
│
└── 💾 qsystem.db                # SQLite 数据库文件

```

## 📝 文件说明

### 核心文件

#### config.py
系统配置文件，包含：
- DeepSeek API Key 和 URL
- Gate.io API Key 和 Secret
- 交易参数（初始资金、手续费等）
- 监控币种列表
- 自动交易配置
- 服务器配置

#### app.py
Flask 主程序，提供：
- Web 界面路由
- RESTful API 接口
- 自动交易循环
- 交易引擎管理

#### database.py
数据库操作模块，管理：
- 交易模型（models）
- 持仓记录（positions）
- 交易历史（trades）
- AI 对话（conversations）
- 账户历史（account_history）
- 系统设置（settings）

#### market_data.py
市场数据获取，提供：
- 实时行情查询
- 批量价格获取
- 技术指标计算（RSI、波动率等）

#### trading_engine.py
AI 交易引擎，实现：
- DeepSeek AI 分析
- 交易决策生成
- 订单执行
- 风险控制

#### gate_trading.py
Gate.io API 封装，支持：
- 行情查询
- 账户余额
- 下单交易
- 订单管理
- 交易历史

### 前端文件

#### templates/index.html
Web 界面，包含：
- 导航栏（LIVE、MODELS、SETTINGS）
- 加密货币行情卡片
- 账户价值图表
- 持仓和交易表格
- 模型管理
- AI 分析
- 设置面板

#### static/style.css
界面样式，实现：
- 现代化设计（参考 open-nof1.ai）
- 响应式布局
- 动画效果
- 主题配色

#### static/app.js
前端逻辑，处理：
- 数据获取和刷新
- 图表渲染
- 用户交互
- API 调用

### 数据文件

#### qsystem.db
SQLite 数据库，存储：
- 所有交易模型
- 持仓和交易记录
- AI 对话历史
- 账户价值历史
- 系统设置

## 🔄 数据流

```
用户操作
   ↓
Web 界面 (index.html + app.js)
   ↓
Flask API (app.py)
   ↓
┌─────────┬─────────────┬──────────────┐
│         │             │              │
Trading   Market Data   Database      Gate.io
Engine    (market_data) (database)    (gate_trading)
   ↓          ↓             ↓             ↓
DeepSeek   Gate.io      SQLite        Gate.io
  AI         API          DB            API
```

## 📦 依赖关系

```
app.py
├── config.py
├── database.py
├── market_data.py
├── trading_engine.py
│   ├── config.py
│   ├── database.py
│   └── market_data.py
└── gate_trading.py
    └── config.py
```

## 🎯 关键流程

### 1. 系统启动
```
app.py
  ├── 加载配置 (config.py)
  ├── 初始化数据库 (database.py)
  ├── 创建市场数据获取器 (market_data.py)
  ├── 加载交易引擎 (trading_engine.py)
  ├── 启动自动交易循环
  └── 启动 Flask 服务器
```

### 2. 添加模型
```
用户输入 → app.js → POST /api/models → app.py
  ├── 保存到数据库 (database.py)
  ├── 创建交易引擎 (trading_engine.py)
  └── 返回成功响应
```

### 3. AI 分析
```
用户点击 → app.js → POST /api/ai/analyze → app.py
  ├── 获取市场数据 (market_data.py)
  ├── 调用交易引擎 (trading_engine.py)
  │   ├── 构建 AI Prompt
  │   ├── 调用 DeepSeek API
  │   ├── 解析 AI 响应
  │   └── 生成交易决策
  ├── 保存对话记录 (database.py)
  └── 返回分析结果
```

### 4. 自动交易
```
定时器触发 → trading_loop() in app.py
  ├── 遍历所有模型
  ├── 对每个币种调用 AI 分析
  ├── 根据决策执行交易 (gate_trading.py)
  ├── 更新持仓和余额 (database.py)
  └── 记录交易日志
```

## 🔧 开发指南

### 添加新功能

1. **后端 API**: 在 `app.py` 添加路由
2. **前端界面**: 在 `templates/index.html` 添加 UI
3. **前端逻辑**: 在 `static/app.js` 添加函数
4. **数据库**: 在 `database.py` 添加方法

### 修改配置

编辑 `config.py` 文件，重启系统生效

### 调试

1. 设置 `DEBUG = True` in `config.py`
2. 查看控制台输出
3. 检查数据库内容：`sqlite3 qsystem.db`

## 📊 数据库表

| 表名 | 说明 | 主要字段 |
|------|------|----------|
| models | 交易模型 | id, name, api_key, initial_capital, current_cash |
| positions | 持仓记录 | id, model_id, symbol, amount, entry_price |
| trades | 交易历史 | id, model_id, symbol, side, amount, price |
| conversations | AI 对话 | id, model_id, symbol, prompt, response |
| account_history | 账户历史 | id, model_id, total_value, timestamp |
| settings | 系统设置 | key, value |

## 🚀 部署

### 本地运行
```bash
python app.py
```

### 服务器部署
```bash
# 使用 gunicorn
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 app:app

# 或使用 supervisor 管理进程
```

### Docker 部署（未来支持）
```bash
docker build -t qsystem .
docker run -p 8000:8000 qsystem
```

---

**更新日期**: 2025-11-16
**版本**: v2.0.0
