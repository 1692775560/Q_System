"""
数据库管理模块
"""
import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional

class Database:
    def __init__(self, db_path: str = 'qsystem.db'):
        self.db_path = db_path
        
    def get_connection(self):
        """获取数据库连接"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_db(self):
        """初始化数据库表"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # 交易模型表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS models (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                api_key TEXT NOT NULL,
                model_name TEXT NOT NULL,
                initial_capital REAL DEFAULT 10000,
                current_cash REAL DEFAULT 10000,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 持仓表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS positions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                model_id INTEGER NOT NULL,
                coin TEXT NOT NULL,
                quantity REAL NOT NULL,
                avg_price REAL NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (model_id) REFERENCES models(id),
                UNIQUE(model_id, coin)
            )
        ''')
        
        # 交易记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                model_id INTEGER NOT NULL,
                coin TEXT NOT NULL,
                action TEXT NOT NULL,
                quantity REAL NOT NULL,
                price REAL NOT NULL,
                pnl REAL DEFAULT 0,
                fee REAL DEFAULT 0,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (model_id) REFERENCES models(id)
            )
        ''')
        
        # AI对话记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                model_id INTEGER NOT NULL,
                coin TEXT NOT NULL,
                prompt TEXT NOT NULL,
                response TEXT NOT NULL,
                decision TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (model_id) REFERENCES models(id)
            )
        ''')
        
        # 账户价值历史表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS account_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                model_id INTEGER NOT NULL,
                total_value REAL NOT NULL,
                cash REAL NOT NULL,
                profit REAL NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (model_id) REFERENCES models(id)
            )
        ''')
        
        # 系统设置表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        print("✅ 数据库初始化完成")
    
    # ============ 模型管理 ============
    
    def add_model(self, name: str, api_key: str, model_name: str, initial_capital: float = 10000) -> int:
        """添加交易模型"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO models (name, api_key, model_name, initial_capital, current_cash)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, api_key, model_name, initial_capital, initial_capital))
        model_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return model_id
    
    def get_all_models(self) -> List[Dict]:
        """获取所有模型"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM models ORDER BY created_at DESC')
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def get_model(self, model_id: int) -> Optional[Dict]:
        """获取单个模型"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM models WHERE id = ?', (model_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    
    def delete_model(self, model_id: int):
        """删除模型"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM models WHERE id = ?', (model_id,))
        cursor.execute('DELETE FROM positions WHERE model_id = ?', (model_id,))
        cursor.execute('DELETE FROM trades WHERE model_id = ?', (model_id,))
        cursor.execute('DELETE FROM conversations WHERE model_id = ?', (model_id,))
        cursor.execute('DELETE FROM account_history WHERE model_id = ?', (model_id,))
        conn.commit()
        conn.close()
    
    def update_cash(self, model_id: int, cash: float):
        """更新现金"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE models SET current_cash = ? WHERE id = ?', (cash, model_id))
        conn.commit()
        conn.close()
    
    # ============ 持仓管理 ============
    
    def get_positions(self, model_id: int) -> List[Dict]:
        """获取持仓"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM positions WHERE model_id = ?', (model_id,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def get_position(self, model_id: int, coin: str) -> Optional[Dict]:
        """获取单个持仓"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM positions WHERE model_id = ? AND coin = ?', (model_id, coin))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    
    def add_position(self, model_id: int, coin: str, quantity: float, avg_price: float):
        """添加持仓"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO positions (model_id, coin, quantity, avg_price)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(model_id, coin) DO UPDATE SET
                quantity = quantity + excluded.quantity,
                avg_price = ((quantity * avg_price) + (excluded.quantity * excluded.avg_price)) / (quantity + excluded.quantity),
                updated_at = CURRENT_TIMESTAMP
        ''', (model_id, coin, quantity, avg_price))
        conn.commit()
        conn.close()
    
    def reduce_position(self, model_id: int, coin: str, quantity: float):
        """减少持仓"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE positions 
            SET quantity = quantity - ?, updated_at = CURRENT_TIMESTAMP
            WHERE model_id = ? AND coin = ?
        ''', (quantity, model_id, coin))
        
        # 如果持仓为0，删除记录
        cursor.execute('DELETE FROM positions WHERE model_id = ? AND coin = ? AND quantity <= 0', (model_id, coin))
        conn.commit()
        conn.close()
    
    # ============ 交易记录 ============
    
    def add_trade(self, model_id: int, coin: str, action: str, quantity: float, price: float, pnl: float = 0, fee: float = 0):
        """添加交易记录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO trades (model_id, coin, action, quantity, price, pnl, fee)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (model_id, coin, action, quantity, price, pnl, fee))
        conn.commit()
        conn.close()
    
    def get_trades(self, model_id: int, limit: int = 100) -> List[Dict]:
        """获取交易记录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM trades 
            WHERE model_id = ? 
            ORDER BY timestamp DESC 
            LIMIT ?
        ''', (model_id, limit))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    # ============ AI对话记录 ============
    
    def add_conversation(self, model_id: int, coin: str, prompt: str, response: str, decision: str = None):
        """添加对话记录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO conversations (model_id, coin, prompt, response, decision)
            VALUES (?, ?, ?, ?, ?)
        ''', (model_id, coin, prompt, response, decision))
        conn.commit()
        conn.close()
    
    def get_conversations(self, model_id: int, limit: int = 50) -> List[Dict]:
        """获取对话记录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM conversations 
            WHERE model_id = ? 
            ORDER BY timestamp DESC 
            LIMIT ?
        ''', (model_id, limit))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    # ============ 账户历史 ============
    
    def add_account_history(self, model_id: int, total_value: float, cash: float, profit: float):
        """添加账户历史"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO account_history (model_id, total_value, cash, profit)
            VALUES (?, ?, ?, ?)
        ''', (model_id, total_value, cash, profit))
        conn.commit()
        conn.close()
    
    def get_account_history(self, model_id: int, limit: int = 100) -> List[Dict]:
        """获取账户历史"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM account_history 
            WHERE model_id = ? 
            ORDER BY timestamp DESC 
            LIMIT ?
        ''', (model_id, limit))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def get_account_history_all(self, limit: int = 100) -> List[Dict]:
        """获取所有模型的账户历史"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM account_history 
            ORDER BY timestamp DESC 
            LIMIT ?
        ''', (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def get_account_value(self, model_id: int) -> Dict:
        """获取账户价值"""
        model = self.get_model(model_id)
        if not model:
            return {'cash': 0, 'initial_capital': 0}
        return {
            'cash': model['current_cash'],
            'initial_capital': model['initial_capital']
        }
    
    # ============ 系统设置 ============
    
    def get_settings(self) -> Dict:
        """获取系统设置"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT key, value FROM settings')
        rows = cursor.fetchall()
        conn.close()
        
        settings = {}
        for row in rows:
            try:
                settings[row['key']] = json.loads(row['value'])
            except:
                settings[row['key']] = row['value']
        
        # 默认设置
        if 'trading_frequency' not in settings:
            settings['trading_frequency'] = 60
        if 'fee_rate' not in settings:
            settings['fee_rate'] = 0.001
        
        return settings
    
    def update_settings(self, settings: Dict):
        """更新系统设置"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        for key, value in settings.items():
            value_str = json.dumps(value) if isinstance(value, (dict, list)) else str(value)
            cursor.execute('''
                INSERT INTO settings (key, value, updated_at)
                VALUES (?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(key) DO UPDATE SET
                    value = excluded.value,
                    updated_at = CURRENT_TIMESTAMP
            ''', (key, value_str))
        
        conn.commit()
        conn.close()
