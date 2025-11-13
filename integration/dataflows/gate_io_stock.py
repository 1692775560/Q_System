"""Gate.io 价格数据适配器"""
import pandas as pd
from datetime import datetime, timedelta
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from gate_api import GateAPI


def get_gate_stock_data(symbol: str, start_date: str, end_date: str = None) -> pd.DataFrame:
    """
    获取Gate.io K线数据，转换为TradingAgents需要的格式
    
    Args:
        symbol: 交易对，如 "BTC_USDT"
        start_date: 开始日期 "YYYY-MM-DD"
        end_date: 结束日期 "YYYY-MM-DD"（可选）
    
    Returns:
        DataFrame with columns: [Date, Open, High, Low, Close, Volume]
    """
    api = GateAPI()
    
    # 处理日期
    if end_date is None:
        end_date = datetime.now().strftime("%Y-%m-%d")
    
    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")
    days = (end - start).days
    
    # Gate.io K线数据（使用1天周期）
    # 注意：这里简化处理，实际应该根据日期范围调整
    limit = min(days + 1, 1000)  # Gate.io限制
    
    try:
        klines = api.get_klines(symbol, interval="1d", limit=limit)
        
        if not klines:
            return pd.DataFrame()
        
        # 转换为DataFrame
        data = []
        for k in klines:
            timestamp = int(k[0])
            dt = datetime.fromtimestamp(timestamp)
            
            # 只保留在日期范围内的数据
            if start <= dt <= end:
                data.append({
                    'Date': dt,
                    'Open': float(k[5]),    # 开盘价
                    'High': float(k[3]),    # 最高价
                    'Low': float(k[4]),     # 最低价
                    'Close': float(k[2]),   # 收盘价
                    'Volume': float(k[1])   # 成交量
                })
        
        df = pd.DataFrame(data)
        if not df.empty:
            df.set_index('Date', inplace=True)
            df.sort_index(inplace=True)
        
        return df
        
    except Exception as e:
        print(f"获取Gate.io数据失败: {e}")
        return pd.DataFrame()


if __name__ == "__main__":
    # 测试
    df = get_gate_stock_data("BTC_USDT", "2024-11-01", "2024-11-14")
    print(df)
