"""市场数据查看"""
import time
from gate_api import GateAPI
from datetime import datetime
from config import MAJOR_PAIRS, POPULAR_PAIRS, ALL_PAIRS


def show_ticker(api, pair):
    """显示行情"""
    ticker = api.get_ticker(pair)
    if ticker:
        print(f"\n{pair} - {datetime.now().strftime('%H:%M:%S')}")
        print(f"价格: {ticker['last']}")
        print(f"涨跌: {ticker['change_percentage']}%")
        print(f"最高: {ticker['high_24h']}")
        print(f"最低: {ticker['low_24h']}")


def show_orderbook(api, pair, depth=5):
    """显示订单簿"""
    book = api.get_orderbook(pair, depth)
    if book:
        print(f"\n{pair} 订单簿")
        print("卖盘:")
        for ask in reversed(book['asks'][:depth]):
            print(f"  {float(ask[0]):.2f} | {float(ask[1]):.6f}")
        print("---")
        print("买盘:")
        for bid in book['bids'][:depth]:
            print(f"  {float(bid[0]):.2f} | {float(bid[1]):.6f}")


def show_klines(api, pair, interval="5m", limit=10):
    """显示K线"""
    klines = api.get_klines(pair, interval, limit)
    if klines:
        print(f"\n{pair} K线 ({interval})")
        for k in klines[-limit:]:
            time_str = datetime.fromtimestamp(int(k[0])).strftime('%m-%d %H:%M')
            print(f"{time_str} O:{k[5]} H:{k[3]} L:{k[4]} C:{k[2]}")


def show_all_tickers(api, pairs):
    """显示多个币种行情"""
    print(f"\n{'币种':<12} {'价格':<15} {'涨跌':<12} {'24h最高':<12} {'24h最低':<12} {'成交量':<12}")
    print("-"*80)
    
    for pair in pairs:
        try:
            ticker = api.get_ticker(pair)
            if ticker:
                coin = pair.replace("_USDT", "")
                price = ticker['last']
                change = ticker['change_percentage']
                high = ticker['high_24h']
                low = ticker['low_24h']
                volume = ticker.get('base_volume', '0')
                
                mark = "🔴" if float(change) < 0 else "🟢"
                print(f"{coin:<12} {price:<15} {mark}{change:<11}% {high:<12} {low:<12} {volume:<12}")
        except:
            pass


def monitor(api, pair, interval=5):
    """实时监控"""
    print(f"监控 {pair}，每{interval}秒刷新，按Ctrl+C停止")
    try:
        while True:
            show_ticker(api, pair)
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\n停止")


if __name__ == "__main__":
    api = GateAPI()
    
    while True:
        print("\n" + "="*50)
        print("GATE 市场数据")
        print("="*50)
        print("1. 查看单个币种行情")
        print("2. 查看主流币种行情")
        print("3. 查看所有币种行情")
        print("4. 查看订单簿")
        print("5. 查看K线")
        print("6. 实时监控")
        print("0. 退出")
        
        choice = input("\n选择: ")
        
        if choice == "1":
            pair = input("交易对(默认BTC_USDT): ").upper() or "BTC_USDT"
            show_ticker(api, pair)
            input("\n按回车继续...")
            
        elif choice == "2":
            print("\n【主流币种行情】")
            show_all_tickers(api, MAJOR_PAIRS)
            input("\n按回车继续...")
            
        elif choice == "3":
            print("\n【所有币种行情】")
            show_all_tickers(api, ALL_PAIRS)
            input("\n按回车继续...")
            
        elif choice == "4":
            pair = input("交易对(默认BTC_USDT): ").upper() or "BTC_USDT"
            show_orderbook(api, pair)
            input("\n按回车继续...")
            
        elif choice == "5":
            pair = input("交易对(默认BTC_USDT): ").upper() or "BTC_USDT"
            show_klines(api, pair)
            input("\n按回车继续...")
            
        elif choice == "6":
            pair = input("交易对(默认BTC_USDT): ").upper() or "BTC_USDT"
            monitor(api, pair)
            
        elif choice == "0":
            print("\n再见!")
            break
