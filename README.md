# GATE 市场数据

## 快速开始

```bash
# 安装依赖
pip install requests

# 查看所有币种行情
python gate_api.py

# 市场概览（推荐）
python market_overview.py

# 交互式监控
python monitor.py
```

## 文件说明

- `config.py` - API配置
- `gate_api.py` - API客户端
- `monitor.py` - 交互式监控工具
- `market_overview.py` - 市场概览（推荐）

## 功能

### 1. 市场概览
- 主流币种行情（BTC、ETH、BNB、SOL、XRP）
- 热门币种行情（ADA、DOGE、LTC等）
- 市场统计（涨跌分布）
- 实时价格和涨跌幅

### 2. 单个币种详情
- 最新价格
- 24小时涨跌
- 最高/最低价
- 成交量

### 3. 订单簿
- 买卖盘深度
- 实时价格档位
- 挂单数量

### 4. K线数据
- 多种时间周期（1m/5m/15m/30m/1h/4h/1d）
- OHLC完整数据
- 历史数据查询

### 5. 实时监控
- 自动刷新
- 多交易对支持
- 可自定义刷新间隔

## 使用示例

```python
from gate_api import GateAPI

api = GateAPI()

# 获取行情
ticker = api.get_ticker("BTC_USDT")
print(f"BTC价格: {ticker['last']}")

# 获取订单簿
book = api.get_orderbook("BTC_USDT", 10)
print(f"最佳买价: {book['bids'][0][0]}")

# 获取K线
klines = api.get_klines("BTC_USDT", "5m", 100)
print(f"最新收盘价: {klines[-1][2]}")
```

## 配置

编辑 `config.py` 修改默认参数：

```python
DEFAULT_PAIR = "BTC_USDT"  # 默认交易对
KLINE_INTERVAL = "5m"      # K线周期
DATA_LIMIT = 100           # 数据条数
```

## 支持的交易对

### 主流币种
- BTC_USDT - 比特币
- ETH_USDT - 以太坊
- BNB_USDT - 币安币
- SOL_USDT - Solana
- XRP_USDT - 瑞波币

### 热门币种
- ADA_USDT - 艾达币
- DOGE_USDT - 狗狗币
- LTC_USDT - 莱特币
- LINK_USDT - Chainlink
- TRX_USDT - 波场
- SHIB_USDT - 柴犬币
- 更多...

## 快速命令

```bash
# 查看10个主流币种
python gate_api.py

# 查看完整市场概览（15+币种）
python market_overview.py

# 交互式菜单
python monitor.py
```
