"""补丁：将Gate.io适配器注册到TradingAgents"""
import sys
import os

# 添加路径
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, project_root)

# 导入Gate.io适配器
from integration.dataflows.gate_io import get_gate_stock_data, get_gate_indicators


def patch_tradingagents():
    """
    动态修补TradingAgents的interface.py，添加gate_io支持
    """
    try:
        # 添加TradingAgents路径
        tradingagents_path = os.path.join(project_root, 'TradingAgents')
        if tradingagents_path not in sys.path:
            sys.path.insert(0, tradingagents_path)
        
        # 导入TradingAgents的interface模块
        from tradingagents.dataflows import interface
        
        # 添加gate_io到VENDOR_LIST
        if "gate_io" not in interface.VENDOR_LIST:
            interface.VENDOR_LIST.append("gate_io")
        
        # 添加gate_io方法映射
        interface.VENDOR_METHODS["get_stock_data"]["gate_io"] = get_gate_stock_data
        interface.VENDOR_METHODS["get_indicators"]["gate_io"] = get_gate_indicators
        
        print("✅ Gate.io适配器已成功注册到TradingAgents")
        return True
        
    except Exception as e:
        print(f"❌ 注册失败: {e}")
        return False


if __name__ == "__main__":
    patch_tradingagents()
