"""测试Gate.io数据适配器"""
import sys
sys.path.insert(0, '.')

from integration.dataflows.gate_io_stock import get_gate_stock_data
from integration.dataflows.gate_io_indicator import get_gate_indicators


def test_stock_data():
    """测试价格数据"""
    print("="*60)
    print("测试1: 获取BTC价格数据")
    print("="*60)
    
    df = get_gate_stock_data("BTC_USDT", "2024-11-01", "2024-11-14")
    
    if not df.empty:
        print("✅ 成功获取数据")
        print(f"\n数据行数: {len(df)}")
        print(f"\n最近5天数据:")
        print(df.tail())
    else:
        print("❌ 获取数据失败")


def test_indicators():
    """测试技术指标"""
    print("\n" + "="*60)
    print("测试2: 计算技术指标")
    print("="*60)
    
    indicators = get_gate_indicators(
        "BTC_USDT", 
        ['MACD', 'RSI', 'MA'], 
        "2024-11-01", 
        "2024-11-14"
    )
    
    if indicators:
        print("✅ 成功计算指标")
        print(f"\n可用指标: {list(indicators.keys())}")
        
        if 'RSI' in indicators:
            print(f"\n最新RSI: {indicators['RSI'].iloc[-1]:.2f}")
        
        if 'MA5' in indicators:
            print(f"最新MA5: {indicators['MA5'].iloc[-1]:.2f}")
    else:
        print("❌ 计算指标失败")


def test_patch():
    """测试补丁"""
    print("\n" + "="*60)
    print("测试3: 注册Gate.io到TradingAgents")
    print("="*60)
    
    from integration.patch_tradingagents import patch_tradingagents
    success = patch_tradingagents()
    
    if success:
        print("✅ 注册成功")
    else:
        print("❌ 注册失败")


if __name__ == "__main__":
    test_stock_data()
    test_indicators()
    test_patch()
    
    print("\n" + "="*60)
    print("✅ 所有测试完成")
    print("="*60)
