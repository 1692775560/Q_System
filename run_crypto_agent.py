"""运行加密货币交易智能体"""
import sys
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()
load_dotenv('TradingAgents/.env')

# 添加路径
sys.path.insert(0, os.path.abspath('.'))
sys.path.insert(0, os.path.abspath('./TradingAgents'))

# 注册Gate.io适配器
from integration.patch_tradingagents import patch_tradingagents
patch_tradingagents()

# 导入配置和框架
from integration.config.crypto_config import CRYPTO_CONFIG
from TradingAgents.tradingagents.graph.trading_graph import TradingAgentsGraph


def run_crypto_analysis(symbol: str, date: str):
    """
    运行加密货币分析
    
    Args:
        symbol: 交易对，如 "BTC_USDT"
        date: 分析日期 "YYYY-MM-DD"
    """
    print("="*60)
    print(f"🤖 启动加密货币交易智能体")
    print(f"📊 交易对: {symbol}")
    print(f"📅 日期: {date}")
    print("="*60)
    
    # 初始化智能体
    ta = TradingAgentsGraph(debug=True, config=CRYPTO_CONFIG.copy())
    
    # 运行分析
    try:
        print("\n🔄 开始分析...")
        _, decision = ta.propagate(symbol, date)
        
        print("\n" + "="*60)
        print("📋 分析结果:")
        print("="*60)
        print(decision)
        print("="*60)
        
        return decision
        
    except Exception as e:
        print(f"\n❌ 分析失败: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    # 示例：分析BTC
    symbol = "BTC_USDT"
    date = "2024-11-14"
    
    decision = run_crypto_analysis(symbol, date)
