"""Gate.io 技术指标适配器"""
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from integration.dataflows.gate_io_stock import get_gate_stock_data


def calculate_macd(df: pd.DataFrame, fast=12, slow=26, signal=9):
    """计算MACD"""
    exp1 = df['Close'].ewm(span=fast, adjust=False).mean()
    exp2 = df['Close'].ewm(span=slow, adjust=False).mean()
    macd = exp1 - exp2
    signal_line = macd.ewm(span=signal, adjust=False).mean()
    histogram = macd - signal_line
    return macd, signal_line, histogram


def calculate_rsi(df: pd.DataFrame, period=14):
    """计算RSI"""
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi


def calculate_bollinger_bands(df: pd.DataFrame, period=20, std=2):
    """计算布林带"""
    sma = df['Close'].rolling(window=period).mean()
    std_dev = df['Close'].rolling(window=period).std()
    upper = sma + (std_dev * std)
    lower = sma - (std_dev * std)
    return upper, sma, lower


def calculate_ma(df: pd.DataFrame, periods=[5, 10, 20, 50]):
    """计算移动平均线"""
    mas = {}
    for period in periods:
        mas[f'MA{period}'] = df['Close'].rolling(window=period).mean()
    return mas


def get_gate_indicators(symbol: str, indicators: list, start_date: str, end_date: str = None, window: int = 100):
    """
    获取技术指标
    
    Args:
        symbol: 交易对
        indicators: 指标列表 ['MACD', 'RSI', 'BOLL', 'MA']
        start_date: 开始日期
        end_date: 结束日期
        window: 数据窗口
    
    Returns:
        dict: 包含各指标的字典
    """
    # 获取价格数据
    df = get_gate_stock_data(symbol, start_date, end_date)
    
    if df.empty:
        return {}
    
    result = {'price_data': df}
    
    # 计算指标
    if 'MACD' in indicators:
        macd, signal, hist = calculate_macd(df)
        result['MACD'] = macd
        result['MACD_signal'] = signal
        result['MACD_hist'] = hist
    
    if 'RSI' in indicators:
        result['RSI'] = calculate_rsi(df)
    
    if 'BOLL' in indicators:
        upper, middle, lower = calculate_bollinger_bands(df)
        result['BOLL_upper'] = upper
        result['BOLL_middle'] = middle
        result['BOLL_lower'] = lower
    
    if 'MA' in indicators:
        mas = calculate_ma(df)
        result.update(mas)
    
    return result


if __name__ == "__main__":
    # 测试
    indicators = get_gate_indicators("BTC_USDT", ['MACD', 'RSI', 'MA'], "2024-11-01", "2024-11-14")
    print("价格数据:")
    print(indicators['price_data'].tail())
    print("\nRSI:")
    print(indicators['RSI'].tail())
