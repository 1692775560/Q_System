"""
市场数据获取模块
"""
import requests
from typing import Dict, Optional

class MarketData:
    def __init__(self):
        self.base_url = "https://api.gateio.ws/api/v4"
        
    def get_ticker(self, coin: str) -> Optional[Dict]:
        """获取币种行情数据"""
        try:
            url = f"{self.base_url}/spot/tickers?currency_pair={coin}_USDT"
            response = requests.get(url, timeout=10)
            
            if response.status_code != 200:
                return None
            
            data = response.json()
            if not data:
                return None
            
            ticker = data[0]
            
            price = float(ticker['last'])
            high_24h = float(ticker['high_24h'])
            low_24h = float(ticker['low_24h'])
            change_24h = float(ticker.get('change_percentage', '0'))
            volume = float(ticker['base_volume'])
            volume_usdt = float(ticker.get('quote_volume', '0'))
            
            # 计算RSI（简化版）
            rsi = 50 + change_24h
            rsi = max(0, min(100, rsi))
            
            # 计算价格位置
            if high_24h != low_24h:
                price_position = ((price - low_24h) / (high_24h - low_24h)) * 100
            else:
                price_position = 50
            
            # 计算波动率
            volatility = ((high_24h - low_24h) / price) * 100 if price > 0 else 0
            
            return {
                'coin': coin,
                'price': price,
                'change_24h': change_24h,
                'high_24h': high_24h,
                'low_24h': low_24h,
                'volume': volume,
                'volume_usdt': volume_usdt,
                'rsi': rsi,
                'price_position': price_position,
                'volatility': volatility,
                'bid': float(ticker.get('lowest_ask', price)),
                'ask': float(ticker.get('highest_bid', price))
            }
        except Exception as e:
            print(f"获取 {coin} 数据失败: {e}")
            return None
    
    def get_batch_tickers(self, coins: list) -> Dict[str, Dict]:
        """批量获取行情数据"""
        result = {}
        for coin in coins:
            data = self.get_ticker(coin)
            if data:
                result[coin] = data
        return result
