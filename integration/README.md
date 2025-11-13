# Gate.io + TradingAgents 整合

## 📁 目录结构

```
integration/
├── dataflows/              # 数据适配器
│   ├── __init__.py
│   ├── gate_io.py         # 主入口
│   ├── gate_io_stock.py   # 价格数据
│   └── gate_io_indicator.py # 技术指标
├── config/                 # 配置
│   └── crypto_config.py   # 加密货币配置
└── patch_tradingagents.py # 动态注册补丁
```

## 🚀 快速开始

### 1. 测试数据适配器
```bash
python test_integration.py
```

### 2. 运行加密货币分析
```bash
python run_crypto_agent.py
```

## 📊 功能说明

### 数据适配器

#### `get_gate_stock_data(symbol, start_date, end_date)`
- 获取K线数据
- 返回pandas DataFrame (OHLCV格式)
- 兼容TradingAgents接口

#### `get_gate_indicators(symbol, indicators, start_date, end_date)`
- 计算技术指标
- 支持: MACD, RSI, BOLL, MA
- 返回指标字典

### 配置

```python
CRYPTO_CONFIG = {
    "data_vendors": {
        "core_stock_apis": "gate_io",
        "technical_indicators": "gate_io",
        "fundamental_data": None,  # 跳过
        "news_data": "openai",
    }
}
```

## 🔧 工作原理

1. **数据层**: Gate.io API → 适配器 → TradingAgents格式
2. **注册**: 动态补丁注册到TradingAgents
3. **分析**: 智能体使用Gate.io数据进行分析
4. **决策**: 输出交易建议

## ⚠️ 注意事项

- 需要配置OpenAI API Key
- Gate.io数据为测试网数据
- 基本面分析已禁用（加密货币无财报）
