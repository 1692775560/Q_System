"""
Gate.io 交易模块
参考 open-nof1.ai 的设计，使用 Gate.io 替代 Binance
"""
import gate_api
from gate_api.exceptions import ApiException, GateApiException
from typing import Dict, Optional, List
import time

class GateTrading:
    """Gate.io 交易客户端"""
    
    def __init__(self, api_key: str = None, api_secret: str = None, testnet: bool = True, base_url: str = None):
        """
        初始化 Gate.io 客户端
        
        Args:
            api_key: API Key（可选，不提供则只能查询公开数据）
            api_secret: API Secret
            testnet: 是否使用测试网
            base_url: 自定义 API URL
        """
        self.testnet = testnet
        
        if api_key and api_secret:
            self.configuration = gate_api.Configuration(
                key=api_key,
                secret=api_secret
            )
            if base_url:
                self.configuration.host = base_url
            elif testnet:
                self.configuration.host = "https://api-testnet.gateapi.io/api/v4"
        else:
            self.configuration = gate_api.Configuration()
        
        self.api_client = gate_api.ApiClient(self.configuration)
        self.spot_api = gate_api.SpotApi(self.api_client)
        self.wallet_api = gate_api.WalletApi(self.api_client)
    
    def get_ticker(self, symbol: str) -> Optional[Dict]:
        """
        获取币种行情
        
        Args:
            symbol: 币种符号，如 'BTC'
            
        Returns:
            行情数据字典
        """
        try:
            currency_pair = f"{symbol}_USDT"
            tickers = self.spot_api.list_tickers(currency_pair=currency_pair)
            
            if not tickers:
                return None
            
            ticker = tickers[0]
            
            return {
                'symbol': symbol,
                'current_price': float(ticker.last),
                'high_24h': float(ticker.high_24h),
                'low_24h': float(ticker.low_24h),
                'change_percentage': float(ticker.change_percentage),
                'base_volume': float(ticker.base_volume),
                'quote_volume': float(ticker.quote_volume),
                'timestamp': int(time.time())
            }
        except GateApiException as e:
            print(f"Gate API error for {symbol}: {e}")
            return None
        except Exception as e:
            print(f"Error getting ticker for {symbol}: {e}")
            return None
    
    def get_batch_tickers(self, symbols: List[str]) -> Dict[str, Dict]:
        """
        批量获取行情
        
        Args:
            symbols: 币种列表
            
        Returns:
            {symbol: ticker_data}
        """
        result = {}
        for symbol in symbols:
            ticker = self.get_ticker(symbol)
            if ticker:
                result[symbol] = ticker
        return result
    
    def get_balance(self) -> Optional[Dict]:
        """
        获取账户余额
        
        Returns:
            余额数据
        """
        try:
            accounts = self.spot_api.list_spot_accounts()
            
            balances = {}
            total_usdt = 0
            
            for account in accounts:
                currency = account.currency
                available = float(account.available)
                locked = float(account.locked)
                total = available + locked
                
                if total > 0:
                    balances[currency] = {
                        'available': available,
                        'locked': locked,
                        'total': total
                    }
                    
                    # 计算 USDT 总值
                    if currency == 'USDT':
                        total_usdt += total
                    else:
                        # 获取当前价格转换为 USDT
                        ticker = self.get_ticker(currency)
                        if ticker:
                            total_usdt += total * ticker['current_price']
            
            return {
                'balances': balances,
                'total_usdt': total_usdt,
                'timestamp': int(time.time())
            }
        except GateApiException as e:
            print(f"Gate API error getting balance: {e}")
            return None
        except Exception as e:
            print(f"Error getting balance: {e}")
            return None
    
    def place_order(self, symbol: str, side: str, amount: float, price: float = None, order_type: str = 'market') -> Optional[Dict]:
        """
        下单
        
        Args:
            symbol: 币种符号
            side: 'buy' 或 'sell'
            amount: 数量
            price: 价格（限价单必填）
            order_type: 'market' 或 'limit'
            
        Returns:
            订单信息
        """
        try:
            currency_pair = f"{symbol}_USDT"
            
            order = gate_api.Order(
                currency_pair=currency_pair,
                side=side,
                amount=str(amount),
                type=order_type
            )
            
            if order_type == 'limit' and price:
                order.price = str(price)
            
            result = self.spot_api.create_order(order)
            
            return {
                'order_id': result.id,
                'symbol': symbol,
                'side': side,
                'amount': float(result.amount),
                'price': float(result.price) if result.price else None,
                'status': result.status,
                'created_at': result.create_time,
                'type': order_type
            }
        except GateApiException as e:
            print(f"Gate API error placing order: {e}")
            return {'error': str(e)}
        except Exception as e:
            print(f"Error placing order: {e}")
            return {'error': str(e)}
    
    def get_order(self, order_id: str, symbol: str) -> Optional[Dict]:
        """
        查询订单
        
        Args:
            order_id: 订单ID
            symbol: 币种符号
            
        Returns:
            订单信息
        """
        try:
            currency_pair = f"{symbol}_USDT"
            order = self.spot_api.get_order(order_id, currency_pair)
            
            return {
                'order_id': order.id,
                'symbol': symbol,
                'side': order.side,
                'amount': float(order.amount),
                'price': float(order.price) if order.price else None,
                'filled_amount': float(order.filled_total) if order.filled_total else 0,
                'status': order.status,
                'created_at': order.create_time
            }
        except GateApiException as e:
            print(f"Gate API error getting order: {e}")
            return None
        except Exception as e:
            print(f"Error getting order: {e}")
            return None
    
    def cancel_order(self, order_id: str, symbol: str) -> bool:
        """
        取消订单
        
        Args:
            order_id: 订单ID
            symbol: 币种符号
            
        Returns:
            是否成功
        """
        try:
            currency_pair = f"{symbol}_USDT"
            self.spot_api.cancel_order(order_id, currency_pair)
            return True
        except GateApiException as e:
            print(f"Gate API error canceling order: {e}")
            return False
        except Exception as e:
            print(f"Error canceling order: {e}")
            return False
    
    def get_trades(self, symbol: str, limit: int = 100) -> List[Dict]:
        """
        获取交易历史
        
        Args:
            symbol: 币种符号
            limit: 返回数量
            
        Returns:
            交易列表
        """
        try:
            currency_pair = f"{symbol}_USDT"
            trades = self.spot_api.list_my_trades(currency_pair, limit=limit)
            
            result = []
            for trade in trades:
                result.append({
                    'id': trade.id,
                    'order_id': trade.order_id,
                    'symbol': symbol,
                    'side': trade.side,
                    'amount': float(trade.amount),
                    'price': float(trade.price),
                    'fee': float(trade.fee),
                    'fee_currency': trade.fee_currency,
                    'timestamp': trade.create_time
                })
            
            return result
        except GateApiException as e:
            print(f"Gate API error getting trades: {e}")
            return []
        except Exception as e:
            print(f"Error getting trades: {e}")
            return []


# 测试代码
if __name__ == "__main__":
    # 创建客户端（不需要 API Key 也可以查询公开数据）
    gate = GateTrading()
    
    # 测试获取行情
    print("=== 测试获取 BTC 行情 ===")
    btc_ticker = gate.get_ticker('BTC')
    if btc_ticker:
        print(f"BTC 价格: ${btc_ticker['current_price']:,.2f}")
        print(f"24h 涨跌: {btc_ticker['change_percentage']}%")
    
    # 测试批量获取
    print("\n=== 测试批量获取行情 ===")
    tickers = gate.get_batch_tickers(['BTC', 'ETH', 'SOL', 'BNB', 'XRP'])
    for symbol, data in tickers.items():
        print(f"{symbol}: ${data['current_price']:,.2f} ({data['change_percentage']:+.2f}%)")
