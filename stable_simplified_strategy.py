#!/usr/bin/env python3
"""
稳定简化版本 - 专注于核心交易逻辑
移除复杂功能，确保基础策略稳定运行
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class StableTradingStrategy:
    def __init__(self, initial_balance=10000, leverage=100):
        self.initial_balance = initial_balance
        self.current_balance = initial_balance
        self.leverage = leverage
        self.positions = []
        self.trades = []
        
        # 核心参数 - 保持简单
        self.first_position_ratio = 0.005  # 0.5%
        self.max_loss_per_trade = 0.01     # 1%
        self.add_position_ratio = 0.4      # 40%
        
        # 简化加仓系统
        self.pyramid_levels = [0.005, 0.01, 0.015, 0.02, 0.025]  # 固定间隔
        self.max_pyramid = 5
        
        # 简化止盈止损
        self.stop_loss_pct = 0.01  # 1%价格止损
        self.take_profit_pct = 0.03  # 3%止盈
    
    def get_current_capital_metrics(self):
        """获取当前资金指标"""
        current_margin = self.current_balance * self.first_position_ratio
        current_stop_loss = self.current_balance * self.max_loss_per_trade
        current_add_margin = current_margin * self.add_position_ratio
        
        return {
            'current_balance': self.current_balance,
            'current_margin': current_margin,
            'current_stop_loss': current_stop_loss,
            'current_add_margin': current_add_margin
        }
    
    def calculate_position_size(self, price):
        """计算仓位大小"""
        metrics = self.get_current_capital_metrics()
        margin = metrics['current_margin']
        position_value = margin * self.leverage
        position_size = position_value / price
        return position_size, margin
    
    def calculate_add_position_size(self, price):
        """计算加仓大小"""
        metrics = self.get_current_capital_metrics()
        add_margin = metrics['current_add_margin']
        add_position_value = add_margin * self.leverage
        add_size = add_position_value / price
        return add_size, add_margin
    
    def should_open_position(self, data, current_index, position_type):
        """简化开仓条件"""
        if len(data) < 50 or current_index < 50:
            return False
            
        current_price = data['close'].iloc[current_index]
        ma_short = data['MA_10'].iloc[current_index]
        ma_long = data['MA_50'].iloc[current_index]
        
        # 简单趋势判断
        if position_type == "long":
            return ma_short > ma_long and (ma_short - ma_long) / ma_long > 0.001
        else:  # short
            return ma_short < ma_long and (ma_long - ma_short) / ma_short > 0.001
    
    def open_position(self, price, position_type):
        """开仓"""
        position_size, margin = self.calculate_position_size(price)
        
        position = {
            'type': position_type,
            'entry_price': price,
            'size': position_size,
            'margin': margin,
            'pyramid_count': 0,
            'segments': [(position_size, price)],
            'first_entry_price': price,
            'max_profit': 0
        }
        
        self.positions.append(position)
        
        print(f"📈 开仓: 价格${price:.2f}, 方向{position_type}")
        print(f"  保证金: ${margin:.2f}, 仓位: {position_size:.6f}")
        
        return True
    
    def should_add_position(self, current_price, position):
        """加仓条件"""
        if position['pyramid_count'] >= self.max_pyramid:
            return False
            
        required_level = self.pyramid_levels[position['pyramid_count']]
        
        if position['type'] == "long":
            price_increase = (current_price - position['first_entry_price']) / position['first_entry_price']
            return price_increase >= required_level
        else:  # short
            price_decrease = (position['first_entry_price'] - current_price) / position['first_entry_price']
            return price_decrease >= required_level
    
    def add_position(self, current_price, position):
        """执行加仓"""
        if not self.should_add_position(current_price, position):
            return False
            
        add_size, add_margin = self.calculate_add_position_size(current_price)
        
        # 更新仓位
        position['size'] += add_size
        position['margin'] += add_margin
        position['pyramid_count'] += 1
        position['segments'].append((add_size, current_price))
        
        print(f"  🎯 第{position['pyramid_count']}次加仓: 价格${current_price:.2f}")
        
        return True
    
    def calculate_position_profit(self, position, current_price):
        """计算仓位盈利"""
        total_profit = 0
        for quantity, entry_price in position['segments']:
            if position['type'] == "long":
                segment_profit = (current_price - entry_price) * quantity
            else:  # short
                segment_profit = (entry_price - current_price) * quantity
            total_profit += segment_profit
        return total_profit
    
    def check_exit_conditions(self, position, current_price):
        """简化退出条件"""
        current_profit = self.calculate_position_profit(position, current_price)
        profit_pct = current_profit / position['margin'] if position['margin'] > 0 else 0
        
        # 金额止损
        max_loss = self.current_balance * self.max_loss_per_trade
        if current_profit <= -max_loss:
            return "loss_limit"
        
        # 价格止盈
        if profit_pct >= self.take_profit_pct:
            return "take_profit"
        
        # 价格止损
        if position['type'] == "long":
            price_change = (current_price - position['first_entry_price']) / position['first_entry_price']
            if price_change <= -self.stop_loss_pct:
                return "price_stop_loss"
        else:  # short
            price_change = (position['first_entry_price'] - current_price) / position['first_entry_price']
            if price_change <= -self.stop_loss_pct:
                return "price_stop_loss"
        
        return None
    
    def close_position(self, position, current_price, exit_reason):
        """平仓"""
        profit = self.calculate_position_profit(position, current_price)
        self.current_balance += profit
        
        # 记录交易
        trade = {
            'type': position['type'],
            'entry_price': position['first_entry_price'],
            'exit_price': current_price,
            'size': position['size'],
            'profit': profit,
            'pyramid_count': position['pyramid_count'],
            'exit_reason': exit_reason
        }
        self.trades.append(trade)
        
        # 移除仓位
        self.positions.remove(position)
        
        profit_color = "💰" if profit > 0 else "��"
        print(f"  {profit_color} 平仓[{exit_reason}]: 盈亏${profit:.2f}, 资金: ${self.current_balance:.2f}")
    
    def run_backtest(self, data):
        """运行回测"""
        print("🚀 运行稳定简化策略")
        print("=" * 50)
        
        for i in range(len(data)):
            current_price = data['close'].iloc[i]
            
            # 检查现有仓位
            for position in self.positions[:]:
                # 检查加仓条件
                self.add_position(current_price, position)
                
                # 检查退出条件
                exit_reason = self.check_exit_conditions(position, current_price)
                if exit_reason:
                    self.close_position(position, current_price, exit_reason)
            
            # 检查开仓条件
            if len(self.positions) == 0:
                if self.should_open_position(data, i, "long"):
                    self.open_position(current_price, "long")
                elif self.should_open_position(data, i, "short"):
                    self.open_position(current_price, "short")
        
        return self.calculate_performance()
    
    def calculate_performance(self):
        """计算策略表现"""
        if not self.trades:
            return {
                'total_return': 0,
                'total_trades': 0,
                'win_rate': 0,
                'profit_factor': 0,
                'avg_win': 0,
                'avg_loss': 0,
                'final_balance': self.current_balance
            }
        
        wins = [t for t in self.trades if t['profit'] > 0]
        losses = [t for t in self.trades if t['profit'] <= 0]
        
        total_profit = sum(t['profit'] for t in wins)
        total_loss = abs(sum(t['profit'] for t in losses))
        
        win_rate = len(wins) / len(self.trades)
        profit_factor = total_profit / total_loss if total_loss > 0 else float('inf')
        
        avg_win = np.mean([t['profit'] for t in wins]) if wins else 0
        avg_loss = np.mean([t['profit'] for t in losses]) if losses else 0
        
        total_return = (self.current_balance - self.initial_balance) / self.initial_balance * 100
        
        return {
            'total_return': total_return,
            'total_trades': len(self.trades),
            'win_rate': win_rate,
            'profit_factor': profit_factor,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'final_balance': self.current_balance,
            'trades': self.trades
        }

def test_stable_strategy():
    """测试稳定策略"""
    print("🧪 测试稳定简化策略")
    
    # 生成测试数据
    np.random.seed(42)
    dates = pd.date_range(start='2024-01-01', periods=1000, freq='h')
    
    prices = [50000]
    for i in range(1, 1000):
        change = np.random.normal(0, 0.002)
        new_price = prices[-1] * (1 + change)
        prices.append(max(new_price, 1000))
    
    data = pd.DataFrame({
        'close': prices,
        'high': [p * 1.001 for p in prices],
        'low': [p * 0.999 for p in prices]
    }, index=dates)
    
    data['MA_10'] = data['close'].rolling(10).mean()
    data['MA_50'] = data['close'].rolling(50).mean()
    
    # 运行策略
    strategy = StableTradingStrategy()
    results = strategy.run_backtest(data)
    
    print(f"\n📊 策略表现:")
    print(f"  总收益率: {results['total_return']:.2f}%")
    print(f"  交易次数: {results['total_trades']}")
    print(f"  胜率: {results['win_rate']:.1%}")
    print(f"  最终资金: ${results['final_balance']:.2f}")
    
    return results

if __name__ == "__main__":
    test_stable_strategy()
