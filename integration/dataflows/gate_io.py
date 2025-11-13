"""Gate.io 数据适配器主入口"""
from .gate_io_stock import get_gate_stock_data
from .gate_io_indicator import get_gate_indicators

__all__ = [
    'get_gate_stock_data',
    'get_gate_indicators',
]
