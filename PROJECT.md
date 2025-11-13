# QSystem - 量化交易系统

## 📦 项目概述

QSystem 是一个集成了 Gate.io 加密货币市场数据和 TradingAgents 多智能体交易框架的量化交易系统。

## 🏗️ 项目结构

```
QSystem/
├── gate_api.py           # Gate.io API客户端
├── config.py             # 配置文件（19个交易对）
├── monitor.py            # 交互式市场监控
├── market_overview.py    # 市场概览工具
├── 币种列表.md           # 支持的币种说明
├── README.md             # 项目文档
├── requirements.txt      # Python依赖
└── TradingAgents/        # 多智能体交易框架（子模块）
```

## 🎯 当前功能

### Gate.io 市场数据系统
- ✅ 19个加密货币交易对实时数据
- ✅ 分类展示（主流币、Layer1、DeFi、Meme、AI概念）
- ✅ 实时价格、涨跌幅、成交量
- ✅ 订单簿深度
- ✅ K线数据
- ✅ 市场统计

### TradingAgents 框架
- ✅ 多智能体协作系统
- ✅ 技术分析师
- ✅ 情绪分析师
- ✅ 新闻分析师
- ✅ 交易员智能体
- ✅ 风险管理

## 🚀 快速开始

### 1. 克隆项目
```bash
git clone --recursive git@github.com:1692775560/QSystem.git
cd QSystem
```

### 2. 安装依赖
```bash
# Gate.io 市场数据
pip install requests

# TradingAgents（可选）
cd TradingAgents
pip install -r requirements.txt
```

### 3. 运行市场监控
```bash
# 查看所有币种
python gate_api.py

# 分类市场概览
python market_overview.py

# 交互式监控
python monitor.py
```

## 📊 支持的交易对

### 主流币种（5个）
- BTC_USDT, ETH_USDT, BNB_USDT, SOL_USDT, XRP_USDT

### Layer1公链（4个）
- ADA_USDT, TRX_USDT, SUI_USDT, ICP_USDT

### DeFi（1个）
- LINK_USDT

### Meme币（2个）
- DOGE_USDT, SHIB_USDT

### AI概念（2个）
- FET_USDT, WLD_USDT

### 其他（5个）
- LTC_USDT, HBAR_USDT, GT_USDT, USDC_USDT, CFX_USDT

## 🔄 版本历史

### v1.0.0 (2024-11-14)
- ✅ Gate.io 市场数据系统
- ✅ 19个交易对支持
- ✅ 集成 TradingAgents 框架
- ✅ 初始版本上传

## 🎯 下一步计划

### 阶段1: 数据整合
- [ ] 创建 Gate.io 数据适配器
- [ ] 实现价格数据接口
- [ ] 实现技术指标接口
- [ ] 注册到 TradingAgents

### 阶段2: 智能体优化
- [ ] 配置加密货币专用智能体
- [ ] 跳过基本面分析（无财报）
- [ ] 优化技术分析
- [ ] 增强情绪分析

### 阶段3: 交易执行
- [ ] Gate.io 交易执行器
- [ ] 风险控制系统
- [ ] 订单管理
- [ ] 实时监控

### 阶段4: 生产优化
- [ ] 性能优化
- [ ] 错误处理
- [ ] 日志系统
- [ ] 回测功能

## 🔧 配置说明

### Gate.io API
编辑 `config.py`:
```python
API_KEY = "your_api_key"
API_SECRET = "your_api_secret"
BASE_URL = "https://api-testnet.gateapi.io/api/v4"
```

### TradingAgents
编辑 `TradingAgents/.env`:
```bash
OPENAI_API_KEY=your_openai_key
ALPHA_VANTAGE_API_KEY=your_alphavantage_key
```

## 📝 使用示例

### 查看市场数据
```python
from gate_api import GateAPI

api = GateAPI()
ticker = api.get_ticker("BTC_USDT")
print(f"BTC价格: {ticker['last']}")
```

### 运行智能体分析（待实现）
```python
from tradingagents.graph.trading_graph import TradingAgentsGraph

ta = TradingAgentsGraph(debug=True, config=config)
decision = ta.propagate("BTC_USDT", "2024-11-14")
```

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 🔗 相关链接

- [Gate.io API文档](https://www.gate.io/docs/developers/apiv4)
- [TradingAgents](https://github.com/TauricResearch/TradingAgents)
- [项目仓库](https://github.com/1692775560/QSystem)

---

**注意**: 本项目仅供学习和研究使用，不构成任何投资建议。
