"""使用指定模型运行分析"""
import sys
import os
import argparse
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 添加路径
sys.path.insert(0, os.path.abspath('.'))
sys.path.insert(0, os.path.abspath('./TradingAgents'))

# 注册Gate.io适配器
from integration.patch_tradingagents import patch_tradingagents
patch_tradingagents()

# 导入配置
from integration.config.crypto_config import CRYPTO_CONFIG
from integration.config.model_configs import get_model_config
from TradingAgents.tradingagents.graph.trading_graph import TradingAgentsGraph


def run_analysis(symbol: str, date: str, model: str = "deepseek"):
    """
    运行分析
    
    Args:
        symbol: 交易对
        date: 日期
        model: 模型配置 (deepseek/openai/hybrid/budget/full)
    """
    print("="*70)
    print(f"🤖 加密货币交易智能体")
    print("="*70)
    print(f"📊 交易对: {symbol}")
    print(f"📅 日期: {date}")
    print(f"🧠 模型: {model}")
    print("="*70)
    
    # 获取模型配置
    model_config = get_model_config(model)
    
    # 合并配置
    config = CRYPTO_CONFIG.copy()
    config.update(model_config)
    
    print(f"\n使用模型:")
    print(f"  深度思考: {config['deep_think_llm']}")
    print(f"  快速响应: {config['quick_think_llm']}")
    print(f"  API地址: {config['backend_url']}")
    print()
    
    # 初始化智能体
    ta = TradingAgentsGraph(debug=True, config=config)
    
    # 运行分析
    try:
        print("🔄 开始分析...\n")
        _, decision = ta.propagate(symbol, date)
        
        print("\n" + "="*70)
        print("📋 分析结果:")
        print("="*70)
        print(decision)
        print("="*70)
        
        return decision
        
    except Exception as e:
        print(f"\n❌ 分析失败: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='运行加密货币交易分析')
    parser.add_argument('symbol', nargs='?', default='BTC_USDT', help='交易对 (默认: BTC_USDT)')
    parser.add_argument('date', nargs='?', default='2024-11-14', help='日期 (默认: 2024-11-14)')
    parser.add_argument('--model', '-m', default='deepseek', 
                       choices=['deepseek', 'openai', 'hybrid', 'budget', 'full', 'local'],
                       help='模型配置 (默认: deepseek)')
    
    args = parser.parse_args()
    
    run_analysis(args.symbol, args.date, args.model)
