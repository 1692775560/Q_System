"""市场概览 - 快速查看所有币种"""
from gate_api import GateAPI
from config import MAJOR_PAIRS, LAYER1_PAIRS, DEFI_PAIRS, MEME_PAIRS, AI_PAIRS, OTHER_PAIRS, ALL_PAIRS
from datetime import datetime


def show_market_overview():
    """显示市场概览"""
    api = GateAPI()
    
    print("\n" + "="*90)
    print(f"市场概览 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*90)
    
    # 主流币种
    print("\n【主流币种】")
    print(f"{'币种':<10} {'价格':<15} {'涨跌':<12} {'24h最高':<12} {'24h最低':<12} {'成交量':<15}")
    print("-"*90)
    
    for pair in MAJOR_PAIRS:
        try:
            ticker = api.get_ticker(pair)
            if ticker:
                coin = pair.replace("_USDT", "")
                price = ticker['last']
                change = float(ticker['change_percentage'])
                high = ticker['high_24h']
                low = ticker['low_24h']
                volume = ticker.get('base_volume', '0')
                
                # 涨跌标记
                if change > 0:
                    mark = "🟢"
                elif change < 0:
                    mark = "🔴"
                else:
                    mark = "⚪"
                
                print(f"{coin:<10} {price:<15} {mark}{change:>+6.2f}% {high:<12} {low:<12} {volume:<15}")
        except:
            pass
    
    # Layer1公链
    print("\n【Layer1公链】")
    print(f"{'币种':<10} {'价格':<15} {'涨跌':<12} {'24h最高':<12} {'24h最低':<12}")
    print("-"*90)
    for pair in LAYER1_PAIRS:
        try:
            ticker = api.get_ticker(pair)
            if ticker:
                coin = pair.replace("_USDT", "")
                price = ticker['last']
                change = float(ticker['change_percentage'])
                high = ticker['high_24h']
                low = ticker['low_24h']
                mark = "🟢" if change > 0 else "🔴" if change < 0 else "⚪"
                print(f"{coin:<10} {price:<15} {mark}{change:>+6.2f}% {high:<12} {low:<12}")
        except:
            pass
    
    # DeFi
    print("\n【DeFi】")
    print(f"{'币种':<10} {'价格':<15} {'涨跌':<12} {'24h最高':<12} {'24h最低':<12}")
    print("-"*90)
    for pair in DEFI_PAIRS:
        try:
            ticker = api.get_ticker(pair)
            if ticker:
                coin = pair.replace("_USDT", "")
                price = ticker['last']
                change = float(ticker['change_percentage'])
                high = ticker['high_24h']
                low = ticker['low_24h']
                mark = "🟢" if change > 0 else "🔴" if change < 0 else "⚪"
                print(f"{coin:<10} {price:<15} {mark}{change:>+6.2f}% {high:<12} {low:<12}")
        except:
            pass
    
    # Meme币
    print("\n【Meme币】")
    print(f"{'币种':<10} {'价格':<15} {'涨跌':<12} {'24h最高':<12} {'24h最低':<12}")
    print("-"*90)
    for pair in MEME_PAIRS:
        try:
            ticker = api.get_ticker(pair)
            if ticker:
                coin = pair.replace("_USDT", "")
                price = ticker['last']
                change = float(ticker['change_percentage'])
                high = ticker['high_24h']
                low = ticker['low_24h']
                mark = "🟢" if change > 0 else "🔴" if change < 0 else "⚪"
                print(f"{coin:<10} {price:<15} {mark}{change:>+6.2f}% {high:<12} {low:<12}")
        except:
            pass
    
    # AI概念
    print("\n【AI概念】")
    print(f"{'币种':<10} {'价格':<15} {'涨跌':<12} {'24h最高':<12} {'24h最低':<12}")
    print("-"*90)
    for pair in AI_PAIRS:
        try:
            ticker = api.get_ticker(pair)
            if ticker:
                coin = pair.replace("_USDT", "")
                price = ticker['last']
                change = float(ticker['change_percentage'])
                high = ticker['high_24h']
                low = ticker['low_24h']
                mark = "🟢" if change > 0 else "🔴" if change < 0 else "⚪"
                print(f"{coin:<10} {price:<15} {mark}{change:>+6.2f}% {high:<12} {low:<12}")
        except:
            pass
    
    # 其他
    print("\n【其他】")
    print(f"{'币种':<10} {'价格':<15} {'涨跌':<12} {'24h最高':<12} {'24h最低':<12}")
    print("-"*90)
    for pair in OTHER_PAIRS:
        try:
            ticker = api.get_ticker(pair)
            if ticker:
                coin = pair.replace("_USDT", "")
                price = ticker['last']
                change = float(ticker['change_percentage'])
                high = ticker['high_24h']
                low = ticker['low_24h']
                mark = "🟢" if change > 0 else "🔴" if change < 0 else "⚪"
                print(f"{coin:<10} {price:<15} {mark}{change:>+6.2f}% {high:<12} {low:<12}")
        except:
            pass
    
    print("\n" + "="*90)
    
    # 统计信息
    print("\n【市场统计】")
    up_count = 0
    down_count = 0
    total_count = 0
    
    for pair in ALL_PAIRS:
        try:
            ticker = api.get_ticker(pair)
            if ticker:
                total_count += 1
                change = float(ticker['change_percentage'])
                if change > 0:
                    up_count += 1
                elif change < 0:
                    down_count += 1
        except:
            pass
    
    if total_count > 0:
        print(f"上涨: {up_count} ({up_count/total_count*100:.1f}%)")
        print(f"下跌: {down_count} ({down_count/total_count*100:.1f}%)")
        print(f"总计: {total_count}")
    
    print("="*90)


if __name__ == "__main__":
    show_market_overview()
