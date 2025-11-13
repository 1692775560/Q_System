"""加密货币交易配置"""
import os
from .model_configs import DEEPSEEK_CONFIG

# 合并DeepSeek配置
CRYPTO_CONFIG = {
    # 项目路径
    "project_dir": os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")),
    "results_dir": "./results",
    
    # LLM设置（使用DeepSeek配置）
    **DEEPSEEK_CONFIG,
    
    # 辩论设置（简化）
    "max_debate_rounds": 1,
    "max_risk_discuss_rounds": 1,
    "max_recur_limit": 50,
    
    # 数据供应商配置
    "data_vendors": {
        "core_stock_apis": "gate_io",       # 使用Gate.io
        "technical_indicators": "gate_io",  # 使用Gate.io
        "fundamental_data": None,           # 跳过基本面
        "news_data": "openai",              # 使用OpenAI获取新闻（可选）
    },
    
    # 智能体配置
    "enable_analysts": {
        "technical": True,      # 启用技术分析
        "sentiment": True,      # 启用情绪分析
        "news": False,          # 禁用新闻（可选）
        "fundamentals": False,  # 禁用基本面
    },
    
    # 加密货币特定配置
    "crypto_specific": {
        "market_type": "crypto",
        "trading_hours": "24/7",
        "default_pairs": [
            "BTC_USDT", "ETH_USDT", "BNB_USDT", 
            "SOL_USDT", "XRP_USDT"
        ],
    }
}
