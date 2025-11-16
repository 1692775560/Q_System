"""
QSystem - AI量化交易系统主程序
参考 Nof1OpenAI 架构，完全重新设计
"""
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import sys
import os
from datetime import datetime

# 添加路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'trading_agent'))

from database import Database
from market_data import MarketData
from trading_engine import TradingEngine

# 导入配置
try:
    from config import (
        DEEPSEEK_API_KEY, DEEPSEEK_MODEL, DEEPSEEK_API_URL,
        GATE_API_KEY, GATE_API_SECRET, GATE_USE_TESTNET, GATE_BASE_URL,
        AUTO_TRADING_ENABLED, TRADING_INTERVAL, AUTO_TRADING_COINS,
        HOST, PORT, DEBUG
    )
except ImportError:
    print("[警告] 未找到 config.py，使用默认配置")
    DEEPSEEK_API_KEY = "sk-your-api-key"
    DEEPSEEK_MODEL = "deepseek-chat"
    DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
    GATE_API_KEY = None
    GATE_API_SECRET = None
    GATE_USE_TESTNET = True
    GATE_BASE_URL = "https://api-testnet.gateapi.io/api/v4"
    AUTO_TRADING_ENABLED = True
    TRADING_INTERVAL = 60
    AUTO_TRADING_COINS = ['BTC', 'ETH', 'SOL']
    HOST = '0.0.0.0'
    PORT = 8000
    DEBUG = False

app = Flask(__name__)
CORS(app)

# 初始化数据库
db = Database('qsystem.db')
db.init_db()

# 市场数据获取器
market_data = MarketData()

# 交易引擎字典 {model_id: TradingEngine}
trading_engines = {}

@app.route('/')
def index():
    """主页"""
    return render_template('index.html')

# ============ 市场数据 API ============

@app.route('/api/market/prices', methods=['GET'])
def get_market_prices():
    """获取市场价格"""
    try:
        coins = ['BTC', 'ETH', 'SOL', 'BNB', 'XRP']
        prices = {}
        
        for coin in coins:
            ticker = market_data.get_ticker(coin)
            if ticker:
                prices[coin] = {
                    'price': ticker['price'],
                    'change_24h': ticker['change_24h'],
                    'name': coin
                }
        
        return jsonify({'success': True, 'data': prices})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/test/gate', methods=['GET'])
def test_gate_connection():
    """测试 Gate.io API 连接"""
    try:
        from gate_trading import GateTrading
        
        # 使用配置的 API
        gate = GateTrading(
            api_key=GATE_API_KEY,
            api_secret=GATE_API_SECRET,
            testnet=GATE_USE_TESTNET,
            base_url=GATE_BASE_URL
        )
        
        # 测试获取行情
        ticker = gate.get_ticker('BTC')
        
        if ticker:
            return jsonify({
                'success': True,
                'message': 'Gate.io API 连接成功！',
                'data': {
                    'testnet': GATE_USE_TESTNET,
                    'base_url': GATE_BASE_URL,
                    'ticker': ticker
                }
            })
        else:
            return jsonify({
                'success': False,
                'error': '无法获取行情数据'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Gate.io API 连接失败: {str(e)}'
        }), 500

@app.route('/api/market/overview', methods=['POST'])
def get_market_overview():
    """获取市场总览"""
    try:
        data = request.json
        coins = data.get('coins', [])
        
        if not coins:
            coins = ['BTC', 'ETH', 'SOL', 'BNB', 'XRP', 'ADA', 'DOGE', 'AVAX', 'DOT', 'MATIC']
        
        market_overview = {}
        for coin in coins:
            ticker = market_data.get_ticker(coin)
            if ticker:
                market_overview[coin] = ticker
        
        return jsonify(market_overview)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============ 交易模型 API ============

@app.route('/api/models', methods=['GET'])
def get_models():
    """获取所有交易模型"""
    try:
        models = db.get_all_models()
        return jsonify(models)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/models', methods=['POST'])
def add_model():
    """添加新的交易模型"""
    try:
        data = request.json
        model_id = db.add_model(
            name=data['name'],
            api_key=data['api_key'],
            model_name=data['model_name'],
            initial_capital=data.get('initial_capital', 10000)
        )
        
        # 创建交易引擎
        trading_engines[model_id] = TradingEngine(
            model_id=model_id,
            api_key=data['api_key'],
            model_name=data['model_name'],
            initial_capital=data.get('initial_capital', 10000),
            db=db,
            market_data=market_data
        )
        
        return jsonify({'id': model_id, 'message': '模型添加成功'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/models/<int:model_id>', methods=['DELETE'])
def delete_model(model_id):
    """删除交易模型"""
    try:
        db.delete_model(model_id)
        if model_id in trading_engines:
            del trading_engines[model_id]
        return jsonify({'message': '模型删除成功'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/dashboard', methods=['GET'])
def get_dashboard():
    """获取总体仪表盘数据"""
    try:
        # 获取所有模型的总值
        models = db.get_all_models()
        total_value = sum(m['current_cash'] for m in models)
        total_initial = sum(m['initial_capital'] for m in models)
        total_change = ((total_value - total_initial) / total_initial * 100) if total_initial > 0 else 0
        
        # 获取账户历史
        history = db.get_account_history_all(limit=50)
        
        # 获取所有持仓
        all_positions = []
        for model in models:
            positions = db.get_positions(model['id'])
            for pos in positions:
                # 获取当前价格
                ticker = market_data.get_ticker(pos['symbol'])
                if ticker:
                    pos['current_price'] = ticker['price']
                all_positions.append(pos)
        
        # 获取最近交易
        all_trades = []
        for model in models:
            trades = db.get_trades(model['id'], limit=10)
            all_trades.extend(trades)
        all_trades.sort(key=lambda x: x['timestamp'], reverse=True)
        
        return jsonify({
            'success': True,
            'data': {
                'total_value': total_value,
                'total_change': total_change,
                'history': history,
                'positions': all_positions,
                'trades': all_trades[:20]
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/models/<int:model_id>/dashboard', methods=['GET'])
def get_model_dashboard(model_id):
    """获取模型仪表盘数据"""
    try:
        # 获取账户信息
        account = db.get_account_value(model_id)
        
        # 获取持仓
        positions = db.get_positions(model_id)
        
        # 计算总资产
        total_value = account['cash']
        for pos in positions:
            current_price = market_data.get_ticker(pos['coin'])
            if current_price:
                total_value += pos['quantity'] * current_price['price']
        
        # 获取历史数据
        history = db.get_account_history(model_id, limit=100)
        
        return jsonify({
            'total_value': total_value,
            'cash': account['cash'],
            'profit': total_value - account['initial_capital'],
            'profit_rate': ((total_value - account['initial_capital']) / account['initial_capital']) * 100,
            'positions_count': len(positions),
            'history': history
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/models/<int:model_id>/positions', methods=['GET'])
def get_model_positions(model_id):
    """获取模型持仓"""
    try:
        positions = db.get_positions(model_id)
        
        # 添加当前价格和盈亏
        for pos in positions:
            current_price = market_data.get_ticker(pos['coin'])
            if current_price:
                pos['current_price'] = current_price['price']
                pos['pnl'] = (current_price['price'] - pos['avg_price']) * pos['quantity']
                pos['pnl_rate'] = ((current_price['price'] - pos['avg_price']) / pos['avg_price']) * 100
        
        return jsonify({'positions': positions})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/models/<int:model_id>/trades', methods=['GET'])
def get_model_trades(model_id):
    """获取模型交易记录"""
    try:
        trades = db.get_trades(model_id, limit=100)
        return jsonify({'trades': trades})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/models/<int:model_id>/analyze', methods=['POST'])
def analyze_trade(model_id):
    """AI交易分析"""
    try:
        data = request.json
        coin = data.get('coin', 'BTC')
        
        if model_id not in trading_engines:
            return jsonify({'error': '模型不存在'}), 404
        
        # 执行AI分析
        engine = trading_engines[model_id]
        decision = engine.analyze(coin)
        
        return jsonify(decision)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/models/<int:model_id>/execute', methods=['POST'])
def execute_trade(model_id):
    """执行交易"""
    try:
        data = request.json
        
        if model_id not in trading_engines:
            return jsonify({'error': '模型不存在'}), 404
        
        engine = trading_engines[model_id]
        result = engine.execute_trade(
            coin=data['coin'],
            action=data['action'],
            quantity=data.get('quantity'),
            price=data.get('price')
        )
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============ 系统设置 API ============

@app.route('/api/settings', methods=['GET'])
def get_settings():
    """获取系统设置"""
    try:
        settings = db.get_settings()
        return jsonify(settings)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/settings', methods=['POST'])
def update_settings():
    """更新系统设置"""
    try:
        data = request.json
        db.update_settings(data)
        return jsonify({'message': '设置已更新'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def init_trading_engines():
    """初始化所有交易引擎"""
    try:
        models = db.get_all_models()
        
        if not models:
            print("[提示] 暂无交易模型")
            return
        
        print(f"\n[初始化] 正在加载交易引擎...")
        for model in models:
            model_id = model['id']
            model_name = model['name']
            
            try:
                trading_engines[model_id] = TradingEngine(
                    model_id=model_id,
                    api_key=model['api_key'],
                    model_name=model['model_name'],
                    initial_capital=model['initial_capital'],
                    db=db,
                    market_data=market_data
                )
                print(f"  ✅ 模型 {model_id} ({model_name})")
            except Exception as e:
                print(f"  ❌ 模型 {model_id} ({model_name}): {e}")
                continue
        
        print(f"[完成] 已初始化 {len(trading_engines)} 个引擎\n")
        
    except Exception as e:
        print(f"[错误] 初始化失败: {e}\n")

def trading_loop():
    """自动交易循环"""
    import time
    
    print("[自动交易] 已启动")
    
    while True:
        try:
            time.sleep(TRADING_INTERVAL)  # 使用配置的交易间隔
            
            if not trading_engines:
                continue
            
            print(f"\n[{datetime.now().strftime('%H:%M:%S')}] 执行自动交易...")
            
            for model_id, engine in trading_engines.items():
                try:
                    # 获取模型信息
                    model = db.get_model(model_id)
                    if not model:
                        continue
                    
                    # 分析主要币种（使用配置）
                    coins = AUTO_TRADING_COINS
                    for coin in coins:
                        decision = engine.analyze(coin)
                        
                        if decision.get('action') == 'BUY' and decision.get('amount', 0) > 0:
                            # 执行买入
                            ticker = market_data.get_ticker(coin)
                            if ticker:
                                quantity = decision['amount'] / ticker['price']
                                result = engine.execute_trade(coin, 'BUY', quantity, ticker['price'])
                                if result.get('success'):
                                    print(f"  ✅ {model['name']}: 买入 {coin} ${decision['amount']:.2f}")
                        
                        elif decision.get('action') == 'SELL':
                            # 检查是否有持仓
                            position = db.get_position(model_id, coin)
                            if position and position['quantity'] > 0:
                                ticker = market_data.get_ticker(coin)
                                if ticker:
                                    result = engine.execute_trade(coin, 'SELL', position['quantity'], ticker['price'])
                                    if result.get('success'):
                                        print(f"  ✅ {model['name']}: 卖出 {coin} {position['quantity']:.6f}")
                    
                    # 更新账户历史
                    account = db.get_account_value(model_id)
                    positions = db.get_positions(model_id)
                    total_value = account['cash']
                    for pos in positions:
                        ticker = market_data.get_ticker(pos['coin'])
                        if ticker:
                            total_value += pos['quantity'] * ticker['price']
                    
                    profit = total_value - account['initial_capital']
                    db.add_account_history(model_id, total_value, account['cash'], profit)
                    
                except Exception as e:
                    print(f"  ❌ 模型 {model_id} 交易失败: {e}")
                    continue
            
        except Exception as e:
            print(f"[错误] 交易循环异常: {e}")
            time.sleep(60)

if __name__ == '__main__':
    import webbrowser
    import threading
    import time
    
    print("\n" + "=" * 60)
    print("🚀 QSystem - AI量化交易系统")
    print("=" * 60)
    
    # 初始化交易引擎
    init_trading_engines()
    
    # 启动自动交易线程（使用配置）
    if AUTO_TRADING_ENABLED:
        trading_thread = threading.Thread(target=trading_loop, daemon=True)
        trading_thread.start()
        print(f"[自动交易] 已启用（间隔: {TRADING_INTERVAL}秒）\n")
    else:
        print("[自动交易] 已禁用\n")
    
    print("=" * 60)
    print(f"📊 服务器: http://localhost:{PORT}")
    print("⌨️  按 Ctrl+C 停止")
    print("=" * 60 + "\n")
    
    # 自动打开浏览器
    def open_browser():
        time.sleep(1.5)
        url = f"http://localhost:{PORT}"
        try:
            webbrowser.open(url)
            print(f"[浏览器] 已打开: {url}\n")
        except Exception as e:
            print(f"[提示] 无法自动打开浏览器: {e}\n")
    
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    browser_thread.start()
    
    app.run(host=HOST, port=PORT, debug=DEBUG, use_reloader=False)
