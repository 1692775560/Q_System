"""
QSystem 配置文件
参考 open-nof1.ai 设计
"""

# DeepSeek API 配置
DEEPSEEK_API_KEY = "sk-04a3755725f1459daaa4cbe1e838cf5c"
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
DEEPSEEK_MODEL = "deepseek-chat"

# Gate.io API 配置（替代 Binance）
GATE_API_KEY = "b9b376f9242672d953ccce7dbf4aa83e"
GATE_API_SECRET = "48e00fc9d8e4dec44dcda26230be522f8fa658c69912568e26c0c4459157e992"
GATE_USE_TESTNET = True  # True=测试网，False=正式网
GATE_BASE_URL = "https://api-testnet.gateapi.io/api/v4"

# 交易配置
DEFAULT_INITIAL_CAPITAL = 10000  # 默认初始资金
TRADE_FEE_RATE = 0.001  # 交易手续费率 0.1%

# 监控币种
MONITOR_COINS = [
    "BTC", "ETH", "SOL", "BNB", "XRP",
    "ADA", "DOGE", "AVAX", "DOT", "MATIC",
    "LINK", "UNI", "ATOM", "LTC", "BCH"
]

# 自动交易配置
AUTO_TRADING_ENABLED = True  # 是否启用自动交易
TRADING_INTERVAL = 60  # 交易间隔（秒）
AUTO_TRADING_COINS = ['BTC', 'ETH', 'SOL']  # 自动交易的币种

# 服务器配置
HOST = '0.0.0.0'
PORT = 8000
DEBUG = False
