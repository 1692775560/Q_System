"""GATE API - 市场数据"""
import requests
from config import BASE_URL


class GateAPI:
    def __init__(self):
        self.base_url = BASE_URL
        
    def _get(self, endpoint, params=None):
        """发送GET请求"""
        url = f"{self.base_url}{endpoint}"
        try:
            r = requests.get(url, params=params)
            r.raise_for_status()
            return r.json()
        except Exception as e:
            print(f"请求失败: {e}")
            return None
    
    def get_ticker(self, pair):
        """获取行情"""
        data = self._get("/spot/tickers", {"currency_pair": pair})
        return data[0] if data and isinstance(data, list) else data
    
    def get_orderbook(self, pair, limit=10):
        """获取订单簿"""
        return self._get("/spot/order_book", {"currency_pair": pair, "limit": limit})
    
    def get_trades(self, pair, limit=100):
        """获取成交记录"""
        return self._get("/spot/trades", {"currency_pair": pair, "limit": limit})
    
    def get_klines(self, pair, interval="5m", limit=100):
        """获取K线数据"""
        return self._get("/spot/candlesticks", {
            "currency_pair": pair,
            "interval": interval,
            "limit": limit
        })


if __name__ == "__main__":
    from config import ALL_PAIRS
    
    api = GateAPI()
    
    print("="*80)
    print(f"GATE市场行情 - 共{len(ALL_PAIRS)}个币种")
    print("="*80)
    
    print(f"{'币种':<10} {'价格':<15} {'涨跌':<12} {'24h最高':<12} {'24h最低':<12} {'成交量':<15}")
    print("-"*80)
    
    for pair in ALL_PAIRS:
        try:
            ticker = api.get_ticker(pair)
            if ticker:
                coin = pair.replace("_USDT", "")
                price = ticker['last']
                change = float(ticker['change_percentage'])
                high = ticker['high_24h']
                low = ticker['low_24h']
                volume = ticker.get('base_volume', '0')
                
                # 根据涨跌显示颜色标记
                if change > 0:
                    mark = "🟢"
                elif change < 0:
                    mark = "🔴"
                else:
                    mark = "⚪"
                
                print(f"{coin:<10} {price:<15} {mark}{change:>+6.2f}% {high:<12} {low:<12} {volume:<15}")
        except:
            pass
    
    print("="*80)
