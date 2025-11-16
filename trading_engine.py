"""
交易引擎模块
"""
import requests
import json
from typing import Dict, Optional
from database import Database
from market_data import MarketData

class TradingEngine:
    def __init__(self, model_id: int, api_key: str, model_name: str, initial_capital: float, db: Database, market_data: MarketData):
        self.model_id = model_id
        self.api_key = api_key
        self.model_name = model_name
        self.initial_capital = initial_capital
        self.db = db
        self.market_data = market_data
        
    def analyze(self, coin: str) -> Dict:
        """AI分析交易机会"""
        try:
            # 获取市场数据
            ticker = self.market_data.get_ticker(coin)
            if not ticker:
                return {'error': '获取市场数据失败'}
            
            # 获取账户信息
            account = self.db.get_account_value(self.model_id)
            positions = self.db.get_positions(self.model_id)
            
            # 构建AI提示词
            prompt = self._build_prompt(coin, ticker, account, positions)
            
            # 调用AI
            ai_response = self._call_ai(prompt)
            
            # 解析AI响应
            decision = self._parse_decision(ai_response, ticker)
            
            # 保存对话记录
            self.db.add_conversation(
                model_id=self.model_id,
                coin=coin,
                prompt=prompt,
                response=ai_response,
                decision=decision.get('action')
            )
            
            return decision
            
        except Exception as e:
            return {'error': str(e)}
    
    def _build_prompt(self, coin: str, ticker: Dict, account: Dict, positions: list) -> str:
        """构建AI提示词"""
        prompt = f"""你是一个专业的加密货币交易员。请分析以下市场数据并给出交易建议。

市场数据:
- 币种: {coin}
- 当前价格: ${ticker['price']:.2f}
- 24h涨跌: {ticker['change_24h']:+.2f}%
- RSI: {ticker['rsi']:.1f}
- 24h最高: ${ticker['high_24h']:.2f}
- 24h最低: ${ticker['low_24h']:.2f}
- 波动率: {ticker['volatility']:.2f}%

账户信息:
- 可用资金: ${account['cash']:.2f}
- 初始资金: ${account['initial_capital']:.2f}

当前持仓:
"""
        
        if positions:
            for pos in positions:
                prompt += f"- {pos['coin']}: {pos['quantity']:.6f} @ ${pos['avg_price']:.2f}\n"
        else:
            prompt += "- 暂无持仓\n"
        
        prompt += """
交易规则:
1. RSI < 30 考虑买入，RSI > 70 考虑卖出
2. 单笔交易不超过总资金的20%
3. 必须设置止损（-5%）和止盈（+10%）
4. 考虑市场波动率和趋势

请以JSON格式回复:
{
    "action": "BUY/SELL/HOLD/WAIT",
    "reason": "决策理由",
    "risk": "LOW/MEDIUM/HIGH",
    "amount": 建议金额(仅BUY时),
    "stop_loss": 止损价格,
    "target": 目标价格,
    "period": "持有周期"
}
"""
        return prompt
    
    def _call_ai(self, prompt: str) -> str:
        """调用AI API"""
        try:
            # DeepSeek API
            url = "https://api.deepseek.com/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            data = {
                "model": self.model_name,
                "messages": [
                    {"role": "system", "content": "你是一个专业的加密货币交易员，擅长技术分析和风险控制。"},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.7
            }
            
            response = requests.post(url, headers=headers, json=data, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                return result['choices'][0]['message']['content']
            else:
                return f"API调用失败: {response.status_code}"
                
        except Exception as e:
            return f"AI调用错误: {str(e)}"
    
    def _parse_decision(self, ai_response: str, ticker: Dict) -> Dict:
        """解析AI决策"""
        try:
            # 尝试提取JSON
            import re
            json_match = re.search(r'\{.*\}', ai_response, re.DOTALL)
            if json_match:
                decision = json.loads(json_match.group())
            else:
                # 如果没有JSON，返回默认决策
                decision = {
                    "action": "WAIT",
                    "reason": ai_response[:200],
                    "risk": "MEDIUM"
                }
            
            # 补充默认值
            if 'amount' not in decision:
                decision['amount'] = 0
            if 'stop_loss' not in decision:
                decision['stop_loss'] = ticker['price'] * 0.95
            if 'target' not in decision:
                decision['target'] = ticker['price'] * 1.10
            if 'period' not in decision:
                decision['period'] = '1-3天'
            
            return decision
            
        except Exception as e:
            return {
                "action": "WAIT",
                "reason": f"解析错误: {str(e)}",
                "risk": "HIGH",
                "amount": 0
            }
    
    def execute_trade(self, coin: str, action: str, quantity: float = None, price: float = None) -> Dict:
        """执行交易"""
        try:
            # 获取当前价格
            if not price:
                ticker = self.market_data.get_ticker(coin)
                if not ticker:
                    return {'error': '获取价格失败'}
                price = ticker['price']
            
            # 获取账户信息
            account = self.db.get_account_value(self.model_id)
            settings = self.db.get_settings()
            fee_rate = settings.get('fee_rate', 0.001)
            
            if action == 'BUY':
                # 买入
                if not quantity:
                    return {'error': '未指定买入数量'}
                
                total_cost = quantity * price
                fee = total_cost * fee_rate
                
                if account['cash'] < total_cost + fee:
                    return {'error': '资金不足'}
                
                # 更新持仓
                self.db.add_position(self.model_id, coin, quantity, price)
                
                # 更新现金
                new_cash = account['cash'] - total_cost - fee
                self.db.update_cash(self.model_id, new_cash)
                
                # 记录交易
                self.db.add_trade(self.model_id, coin, 'BUY', quantity, price, 0, fee)
                
                return {
                    'success': True,
                    'action': 'BUY',
                    'coin': coin,
                    'quantity': quantity,
                    'price': price,
                    'fee': fee,
                    'total': total_cost + fee
                }
                
            elif action == 'SELL':
                # 卖出
                position = self.db.get_position(self.model_id, coin)
                if not position:
                    return {'error': '无持仓'}
                
                if not quantity:
                    quantity = position['quantity']
                
                if quantity > position['quantity']:
                    return {'error': '持仓不足'}
                
                total_value = quantity * price
                fee = total_value * fee_rate
                pnl = (price - position['avg_price']) * quantity - fee
                
                # 更新持仓
                self.db.reduce_position(self.model_id, coin, quantity)
                
                # 更新现金
                new_cash = account['cash'] + total_value - fee
                self.db.update_cash(self.model_id, new_cash)
                
                # 记录交易
                self.db.add_trade(self.model_id, coin, 'SELL', quantity, price, pnl, fee)
                
                return {
                    'success': True,
                    'action': 'SELL',
                    'coin': coin,
                    'quantity': quantity,
                    'price': price,
                    'fee': fee,
                    'pnl': pnl,
                    'total': total_value - fee
                }
            
            else:
                return {'error': '无效的操作'}
                
        except Exception as e:
            return {'error': str(e)}
