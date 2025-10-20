# enhanced_strategy_with_orderbook.py
# 完整的智能盘口评分系统 - 直接可运行版本

import time
from typing import Dict, Any

class OrderBookScoringSystem:
    """盘口评分系统"""
    
    def __init__(self, exchange):
        self.exchange = exchange
        self.score_weights = {
            'spread': 0.3,      # 价差权重 30%
            'depth': 0.25,      # 深度权重 25%
            'imbalance': 0.25,  # 不平衡权重 25%
            'momentum': 0.2     # 动量权重 20%
        }
    
    def get_market_state(self, symbol_data):
        """判断当前市场状态"""
        volatility = symbol_data.get('volatility', 0)
        trend_strength = abs(symbol_data.get('trend_strength', 0))
        
        if volatility > 0.05:  # 高波动
            return 'high_volatility'
        elif trend_strength > 0.003:  # 强趋势
            return 'trending'
        elif volatility < 0.01:  # 低波动
            return 'low_volatility'
        else:
            return 'ranging'
    
    def calculate_spread_score(self, order_book):
        """计算价差分数"""
        try:
            if not order_book or 'bids' not in order_book or 'asks' not in order_book:
                return 0.5
                
            bid_price = order_book['bids'][0][0] if order_book['bids'] else 0
            ask_price = order_book['asks'][0][0] if order_book['asks'] else 0
            
            if bid_price == 0 or ask_price == 0:
                return 0.5
                
            mid_price = (bid_price + ask_price) / 2
            spread = (ask_price - bid_price) / mid_price
            
            # 价差越小分数越高
            if spread <= 0.0001:  # 0.01%
                return 1.0
            elif spread <= 0.0005:  # 0.05%
                return 0.8
            elif spread <= 0.001:   # 0.1%
                return 0.6
            elif spread <= 0.002:   # 0.2%
                return 0.4
            else:
                return 0.2
        except Exception as e:
            print(f"计算价差分数错误: {e}")
            return 0.5
