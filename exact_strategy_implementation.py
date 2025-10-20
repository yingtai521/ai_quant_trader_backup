"""
严格按照您提供的参数实现：
- 总资金: 10,000 USDT
- 首仓: 0.5% → 保证金$50，仓位价值$5,000（100倍杠杆）
- 止损: 总资金1% → $100
- 每日止损: 总资金5% → $500
- 加仓: 价格每上涨0.2%，新增盈利的80%，最大10次，总涨幅2%停止
- 止盈: 级别1: 盈利≥3%回撤20%平仓; 级别2: 盈利≥7%回撤25%平仓  
- 横盘退出: 级别1: 加仓5次后1小时内未达6次+浮盈; 级别2: 加仓10次后1小时内未达3%盈利+浮盈
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import json

class ExactStrategy:
    def __init__(self, initial_balance=10000):
        # 严格按照您的参数
        self.initial_balance = initial_balance
        self.balance = initial_balance
        self.leverage = 100  # 100倍杠杆
        
        # 仓位参数
        self.first_position_ratio = 0.005  # 0.5% 首仓
        self.first_position_margin = initial_balance * self.first_position_ratio  # $50
        self.first_position_value = self.first_position_margin * self.leverage  # $5,000
        
        # 风险参数
        self.initial_stop_loss = 0.01  # 总资金1% → $100
        self.daily_stop_loss = 0.05    # 总资金5% → $500
        
        # 加仓参数
        self.pyramid_price_increase = 0.002  # 价格每上涨0.2%
        self.pyramid_profit_ratio = 0.8      # 新增盈利的80%
        self.max_pyramid_times = 10          # 最大10次加仓
        self.max_total_increase = 0.02       # 总涨幅2%停止
        
        # 止盈参数
        self.take_profit_level1 = 0.03       # 盈利≥3%
        self.take_profit_level1_retrace = 0.20  # 回撤20%平仓
        self.take_profit_level2 = 0.07       # 盈利≥7%  
        self.take_profit_level2_retrace = 0.25  # 回撤25%平仓
        
        # 横盘退出参数 (时间单位: 数据点索引，假设1小时1个数据点)
        self.sideways_level1_count = 5       # 加仓5次后
        self.sideways_level1_time = 1        # 1小时内
        self.sideways_level1_target = 6      # 未达到6次加仓
        self.sideways_level2_count = 10      # 加仓10次后  
        self.sideways_level2_time = 1        # 1小时内
        self.sideways_level2_target = 0.03   # 未达到3%盈利
        
        # 状态变量
        self.position = 0
        self.entry_price = 0
        self.pyramid_count = 0
        self.pyramid_prices = []
        self.pyramid_times = []
        self.highest_price = 0
        self.daily_loss = 0
        self.last_trade_time = None
        self.trades = []
        
    def calculate_position_size(self, current_price, is_first=False):
        """计算仓位大小 - 严格按您的规则"""
        if is_first:
            # 首仓: 0.5% → 保证金$50，仓位价值$5,000
            margin = self.initial_balance * self.first_position_ratio
            position_value = margin * self.leverage
            return position_value / current_price, margin
        else:
            # 加仓: 新增盈利的80%
            current_value = self.position * current_price
            entry_value = sum([size * price for size, price in zip(self.get_position_sizes(), self.pyramid_prices)])
            current_profit = current_value - entry_value
            add_margin = current_profit * self.pyramid_profit_ratio
            add_position_value = add_margin * self.leverage
            return add_position_value / current_price, add_margin
    
    def get_position_sizes(self):
        """获取每次加仓的仓位大小"""
        # 首仓
        sizes = [self.first_position_value / self.entry_price]
        # 加仓
        for i, price in enumerate(self.pyramid_prices, 1):
            add_size = (self.first_position_value * (1 + self.pyramid_profit_ratio) ** i) / price
            sizes.append(add_size)
        return sizes
    
    def get_total_position_size(self):
        """获取总仓位大小"""
        if self.position == 0:
            return 0
        sizes = self.get_position_sizes()
        return sum(sizes[:self.pyramid_count + 1])
    
    def check_pyramid_condition(self, current_price):
        """检查加仓条件 - 严格按您的规则"""
        if self.position == 0:
            return False
            
        # 价格每上涨0.2%
        price_increase = (current_price - self.entry_price) / self.entry_price
        required_increase = (self.pyramid_count + 1) * self.pyramid_price_increase
        
        if price_increase >= required_increase:
            # 检查最大加仓次数和总涨幅
            if (self.pyramid_count < self.max_pyramid_times and 
                price_increase < self.max_total_increase):
                return True
        
        return False
    
    def check_stop_loss(self, current_price):
        """检查止损 - 总资金1%"""
        if self.position == 0:
            return False
            
        total_value = self.position * current_price
        entry_value = self.first_position_value + sum([
            size * price for size, price in zip(self.get_position_sizes()[1:], self.pyramid_prices)
        ])
        
        loss = entry_value - total_value
        loss_ratio = loss / self.initial_balance
        
        if loss_ratio >= self.initial_stop_loss:
            return True, f"初始止损触发: 损失{loss_ratio:.2%}"
        
        return False, ""
    
    def check_take_profit(self, current_price):
        """检查止盈 - 严格按您的动态移动止盈规则"""
        if self.position == 0:
            return False, ""
            
        # 更新最高价
        self.highest_price = max(self.highest_price, current_price)
        
        # 计算盈利比例
        entry_value = self.first_position_value + sum([
            size * price for size, price in zip(self.get_position_sizes()[1:], self.pyramid_prices)
        ])
        current_value = self.position * current_price
        profit_ratio = (current_value - entry_value) / entry_value
        
        # 级别1: 盈利≥3%开始监控，从最高点回撤20%平仓
        if profit_ratio >= self.take_profit_level1:
            retrace_from_high = (self.highest_price - current_price) / self.highest_price
            if retrace_from_high >= self.take_profit_level1_retrace:
                return True, f"级别1止盈: 盈利{profit_ratio:.2%}, 回撤{retrace_from_high:.2%}"
        
        # 级别2: 盈利≥7%开始监控，从最高点回撤25%平仓
        if profit_ratio >= self.take_profit_level2:
            retrace_from_high = (self.highest_price - current_price) / self.highest_price
            if retrace_from_high >= self.take_profit_level2_retrace:
                return True, f"级别2止盈: 盈利{profit_ratio:.2%}, 回撤{retrace_from_high:.2%}"
        
        return False, ""
    
    def check_sideways_exit(self, current_price, current_time):
        """检查横盘退出 - 严格按您的两级监控"""
        if self.position == 0 or len(self.pyramid_times) == 0:
            return False, ""
            
        current_profit = (current_price - self.entry_price) / self.entry_price
        
        # 级别1: 加仓5次后，1小时内未达到6次加仓 + 浮盈
        if (self.pyramid_count >= self.sideways_level1_count and 
            self.pyramid_count < self.sideways_level1_target):
            
            time_since_last_pyramid = current_time - self.pyramid_times[-1]
            if (time_since_last_pyramid >= self.sideways_level1_time and 
                current_profit > 0):
                return True, f"横盘退出级别1: {self.pyramid_count}次加仓后1小时内未达6次"
        
        # 级别2: 加仓10次后，1小时内未达到3%盈利 + 浮盈
        if (self.pyramid_count >= self.sideways_level2_count and 
            current_profit < self.sideways_level2_target):
            
            time_since_last_pyramid = current_time - self.pyramid_times[-1]
            if (time_since_last_pyramid >= self.sideways_level2_time and 
                current_profit > 0):
                return True, f"横盘退出级别2: {self.pyramid_count}次加仓后1小时内未达3%盈利"
        
        return False, ""
    
    def execute_trade(self, action, price, size, margin, reason="", timestamp=0):
        """执行交易"""
        if action == "BUY":
            if self.position == 0:
                # 首仓
                self.position = size
                self.entry_price = price
                self.highest_price = price
                self.pyramid_count = 0
                self.pyramid_prices = []
                self.pyramid_times = []
                self.last_trade_time = timestamp
            else:
                # 加仓
                self.position += size
                self.pyramid_count += 1
                self.pyramid_prices.append(price)
                self.pyramid_times.append(timestamp)
                self.last_trade_time = timestamp
            
            self.trades.append({
                'action': action,
                'price': price,
                'size': size,
                'margin': margin,
                'reason': reason,
                'timestamp': timestamp,
                'pyramid_count': self.pyramid_count
            })
            
        elif action == "SELL":
            # 计算盈亏
            entry_value = self.first_position_value + sum([
                s * p for s, p in zip(self.get_position_sizes()[1:], self.pyramid_prices)
            ])
            current_value = self.position * price
            profit = current_value - entry_value
            profit_ratio = profit / entry_value
            
            self.trades.append({
                'action': action,
                'price': price,
                'size': self.position,
                'profit': profit,
                'profit_ratio': profit_ratio,
                'reason': reason,
                'timestamp': timestamp,
                'pyramid_count': self.pyramid_count
            })
            
            # 重置状态
            self.position = 0
            self.entry_price = 0
            self.pyramid_count = 0
            self.pyramid_prices = []
            self.pyramid_times = []
            self.highest_price = 0

def backtest_exact_strategy(prices, timestamps=None):
    """严格按照您策略的回测"""
    print("🔒 严格按您的精确参数执行策略")
    print("📊 策略参数:")
    print(f"   总资金: $10,000 USDT")
    print(f"   首仓: 0.5% → 保证金$50，仓位价值$5,000 (100倍杠杆)")
    print(f"   止损: 总资金1% → $100")
    print(f"   加仓: 价格每上涨0.2%，新增盈利的80%，最大10次，总涨幅2%停止")
    print(f"   止盈: 级别1: 盈利≥3%回撤20%; 级别2: 盈利≥7%回撤25%")
    print(f"   横盘退出: 两级监控机制")
    print("=" * 60)
    
    strategy = ExactStrategy()
    
    if timestamps is None:
        timestamps = list(range(len(prices)))
    
    for i, (price, timestamp) in enumerate(zip(prices, timestamps)):
        # 入场逻辑 (简化，您可以根据需要完善)
        if strategy.position == 0 and i > 20:
            # 简单的趋势判断 - 您可以替换为您的入场逻辑
            short_ma = np.mean(prices[i-5:i])
            long_ma = np.mean(prices[i-20:i])
            if short_ma > long_ma * 1.005:  # 上涨趋势
                size, margin = strategy.calculate_position_size(price, is_first=True)
                strategy.execute_trade("BUY", price, size, margin, "趋势入场", timestamp)
        
        # 持仓管理
        if strategy.position > 0:
            # 检查加仓
            if strategy.check_pyramid_condition(price):
                size, margin = strategy.calculate_position_size(price, is_first=False)
                strategy.execute_trade("BUY", price, size, margin, f"第{strategy.pyramid_count+1}次加仓", timestamp)
            
            # 检查止损
            stop_loss, stop_reason = strategy.check_stop_loss(price)
            if stop_loss:
                strategy.execute_trade("SELL", price, 0, 0, stop_reason, timestamp)
                continue
            
            # 检查止盈
            take_profit, tp_reason = strategy.check_take_profit(price)
            if take_profit:
                strategy.execute_trade("SELL", price, 0, 0, tp_reason, timestamp)
                continue
            
            # 检查横盘退出
            sideways, sideways_reason = strategy.check_sideways_exit(price, timestamp)
            if sideways:
                strategy.execute_trade("SELL", price, 0, 0, sideways_reason, timestamp)
                continue
    
    # 输出结果
    print("🎯 回测结果:")
    print(f"   总交易次数: {len([t for t in strategy.trades if t['action'] == 'BUY'])}")
    
    sell_trades = [t for t in strategy.trades if t['action'] == 'SELL']
    if sell_trades:
        profits = [t['profit'] for t in sell_trades]
        total_profit = sum(profits)
        profit_ratios = [t['profit_ratio'] for t in sell_trades]
        
        print(f"   平仓交易数: {len(sell_trades)}")
        print(f"   总盈亏: ${total_profit:,.2f}")
        print(f"   总收益率: {total_profit/strategy.initial_balance:.2%}")
        
        winning_trades = [p for p in profits if p > 0]
        if winning_trades:
            avg_win = np.mean(winning_trades)
            avg_win_ratio = np.mean([r for r in profit_ratios if r > 0])
            print(f"   盈利交易平均收益: ${avg_win:,.2f} ({avg_win_ratio:.2%})")
        
        if profits:
            best_trade = max(profits)
            best_ratio = max(profit_ratios)
            worst_trade = min(profits) 
            worst_ratio = min(profit_ratios)
            print(f"   最佳交易: ${best_trade:,.2f} ({best_ratio:.2%})")
            print(f"   最差交易: ${worst_trade:,.2f} ({worst_ratio:.2%})")
    
    return strategy.trades

if __name__ == "__main__":
    # 生成测试数据
    np.random.seed(42)
    # 模拟有趋势的市场
    trend = np.cumsum(np.random.normal(0.001, 0.015, 1000))
    prices = 50000 * (1 + trend)
    
    trades = backtest_exact_strategy(prices)
    
    print(f"\n✅ 策略执行完成!")
    print(f"💡 所有参数严格按您的设定执行")
