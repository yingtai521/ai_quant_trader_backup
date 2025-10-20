"""
完整修复的策略类 - 包含所有必要方法
用于本地回测测试
"""

import pandas as pd
import numpy as np
import time
import logging
from typing import Dict, List, Any, Optional

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class CompleteTradingStrategy:
    def __init__(self, initial_balance: float = 10000):
        self.balance = initial_balance
        self.positions = {}  # 持仓记录
        self.position_size_percent = 0.005  # 0.5%
        self.stop_loss_amount = 100  # 每单最大亏损$100
        self.max_add_positions = 5  # 最大加仓次数
        self.consolidation_timers = {}  # 横盘计时器
        
        # 策略参数
        self.volatility_threshold = 0.02  # 波动率阈值
        self.confidence_threshold = 0.40  # 置信度阈值
        
    def calculate_position_size(self, symbol: str, price: float) -> float:
        """计算仓位大小"""
        position_value = self.balance * self.position_size_percent
        logger.info(f"💰 仓位计算: 总资金${self.balance:.2f}, 仓位比例{self.position_size_percent*100}%, 仓位金额${position_value:.2f}")
        return position_value
    
    def should_open_position(self, symbol: str, current_price: float, order_book: Dict) -> bool:
        """判断是否应该开仓"""
        try:
            # 简化版开仓条件 - 基于盘口和价格
            order_book_score = self.calculate_order_book_score(order_book)
            
            # 模拟一些开仓逻辑
            price_change = np.random.random()  # 模拟价格变化
            
            # 基础开仓条件
            if order_book_score > 0.3 and price_change > 0.4:
                logger.info(f"🎯 {symbol} 开仓条件满足: 盘口评分{order_book_score:.2f}, 价格变化{price_change:.2f}")
                return True
            
            logger.info(f"⏳ {symbol} 开仓条件不满足: 盘口评分{order_book_score:.2f}, 价格变化{price_change:.2f}")
            return False
            
        except Exception as e:
            logger.error(f"开仓条件判断错误: {e}")
            return False
    
    def calculate_order_book_score(self, order_book: Dict) -> float:
        """计算盘口评分"""
        try:
            bids = order_book.get('bids', [])
            asks = order_book.get('asks', [])
            
            if not bids or not asks:
                return 0.0
                
            # 简化评分逻辑 - 基于买卖盘量比
            bid_volume = sum([bid[1] for bid in bids[:3]])  # 前3档买单量
            ask_volume = sum([ask[1] for ask in asks[:3]])  # 前3档卖单量
            
            if bid_volume + ask_volume == 0:
                return 0.0
                
            score = bid_volume / (bid_volume + ask_volume)
            logger.info(f"📊 盘口评分: 买量{bid_volume:.2f}, 卖量{ask_volume:.2f}, 评分{score:.2f}")
            return score
            
        except Exception as e:
            logger.error(f"盘口评分计算错误: {e}")
            return 0.0
    
    def open_position(self, symbol: str, price: float, order_book: Dict):
        """开仓"""
        try:
            position_size = self.calculate_position_size(symbol, price)
            
            if symbol not in self.positions:
                self.positions[symbol] = []
            
            # 记录开仓
            position = {
                'entry_price': price,
                'size': position_size,
                'timestamp': time.time(),
                'add_count': 0
            }
            self.positions[symbol].append(position)
            
            logger.info(f"🎯 {symbol} 开仓成功: 价格${price:.4f}, 金额${position_size:.2f}")
            
            # 重置横盘计时器
            self.consolidation_timers[symbol] = time.time()
            
        except Exception as e:
            logger.error(f"开仓失败: {e}")
    
    def add_to_position(self, symbol: str, current_price: float, current_time: float):
        """加仓"""
        if symbol not in self.positions or not self.positions[symbol]:
            return False
            
        position = self.positions[symbol][-1]  # 获取最新仓位
        add_count = position.get('add_count', 0)
        
        if add_count >= self.max_add_positions:
            logger.info(f"⏹️ {symbol} 已达到最大加仓次数{self.max_add_positions}")
            return False
        
        # 加仓逻辑
        add_price = position['entry_price'] * (1 + (add_count + 1) * 0.005)  # 0.5%递增
        if current_price >= add_price:
            add_size = position['size'] * 0.4  # 加仓金额为首仓的40%
            position['add_count'] = add_count + 1
            logger.info(f"🔼 {symbol} 第{position['add_count']}次加仓: 价格${current_price:.4f}, 金额${add_size:.2f}")
            return True
            
        return False
    
    def check_exit_conditions(self, symbol: str, current_price: float, current_time: float) -> Optional[str]:
        """检查退出条件"""
        if symbol not in self.positions or not self.positions[symbol]:
            return None
            
        position = self.positions[symbol][-1]
        entry_price = position['entry_price']
        profit_loss = (current_price - entry_price) / entry_price * 100
        
        # 止损检查
        if profit_loss <= -2:  # 2%止损
            logger.info(f"🔻 {symbol} 触发止损: 盈亏{profit_loss:.2f}%")
            return "stop_loss"
        
        # 止盈检查
        if profit_loss >= 5:  # 5%止盈
            logger.info(f"🔼 {symbol} 触发止盈: 盈亏{profit_loss:.2f}%")
            return "take_profit"
            
        return None

# 测试完整策略
if __name__ == "__main__":
    print("🧪 测试完整策略类")
    strategy = CompleteTradingStrategy()
    
    # 测试所有核心方法
    print(f"💰 初始资金: ${strategy.balance}")
    
    # 测试仓位计算
    position_size = strategy.calculate_position_size("BTCUSDT", 50000)
    print(f"📊 仓位计算: ${position_size:.2f}")
    
    # 测试开仓条件
    order_book = {
        'bids': [[49900, 10], [49800, 15], [49700, 20]],
        'asks': [[50100, 12], [50200, 8], [50300, 5]]
    }
    should_open = strategy.should_open_position("BTCUSDT", 50000, order_book)
    print(f"🎯 开仓条件: {should_open}")
    
    # 测试开仓
    if should_open:
        strategy.open_position("BTCUSDT", 50000, order_book)
        print(f"📈 开仓后持仓: {len(strategy.positions.get('BTCUSDT', []))}个仓位")
        
        # 测试退出条件
        exit_reason = strategy.check_exit_conditions("BTCUSDT", 48000, time.time())
        print(f"🔚 退出检查: {exit_reason}")
    
    print("✅ 完整策略类测试完成！")
