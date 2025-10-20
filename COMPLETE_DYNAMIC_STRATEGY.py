"""
完整动态资金管理策略
包含：动态资金计算 + 固定加仓间隔 + 双重止盈机制
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class CompleteDynamicStrategy:
    def __init__(self, initial_balance=10000):
        self.initial_balance = initial_balance
        self.balance = initial_balance
        self.leverage = 100
        self.positions = []
        self.trades = []
        
        # 动态资金管理参数
        self.first_position_ratio = 0.005  # 0.5% 动态计算
        self.max_loss_per_trade = 0.01     # 1% 动态计算
        self.add_position_ratio = 0.4      # 固定比例
        
        # 加仓参数
        self.pyramid_levels = [0.005, 0.01, 0.015, 0.02, 0.025]  # 0.5%, 1%, 1.5%, 2%, 2.5%
        self.max_pyramid = 5
        
        # 止盈参数
        self.trailing_stop_levels = {
            0.03: 0.25,  # 3%盈利 → 回撤25%平仓
            0.07: 0.30   # 7%盈利 → 回撤30%平仓
        }
        
        # 横盘退出参数
        self.consolidation_start_after = 2
        self.consolidation_exit_hours = 1
    
    def get_current_capital_metrics(self):
        """获取当前资金指标"""
        current_margin = self.balance * self.first_position_ratio
        current_stop_loss = self.balance * self.max_loss_per_trade
        current_add_margin = current_margin * self.add_position_ratio
        
        return {
            'current_balance': self.balance,
            'current_margin': current_margin,
            'current_stop_loss': current_stop_loss,
            'current_add_margin': current_add_margin
        }
    
    def calculate_position_size(self, price):
        """动态计算仓位大小"""
        metrics = self.get_current_capital_metrics()
        margin = metrics['current_margin']
        position_value = margin * self.leverage
        position_size = position_value / price
        return position_size, margin, metrics['current_stop_loss']
    
    def calculate_add_position_size(self, price):
        """动态计算加仓大小"""
        metrics = self.get_current_capital_metrics()
        add_margin = metrics['current_add_margin']
        add_position_value = add_margin * self.leverage
        add_size = add_position_value / price
        return add_size, add_margin
    
    def should_open_position(self, data, current_index, position_type):
        """开仓条件判断"""
        if len(data) < 50 or current_index < 50:
            return False
            
        current_price = data['close'].iloc[current_index]
        ma_short = data['MA_10'].iloc[current_index]
        ma_long = data['MA_50'].iloc[current_index]
        
        if position_type == "long" and ma_short > ma_long:
            trend_strength = (ma_short - ma_long) / ma_long
            return trend_strength > 0.001
        elif position_type == "short" and ma_short < ma_long:
            trend_strength = (ma_long - ma_short) / ma_short
            return trend_strength > 0.001
        
        return False
    
    def open_position(self, price, position_type):
        """开仓 - 动态资金计算"""
        position_size, margin, stop_loss_amount = self.calculate_position_size(price)
        
        position = {
            'type': position_type,
            'entry_price': price,
            'size': position_size,
            'margin': margin,
            'stop_loss_amount': stop_loss_amount,
            'pyramid_count': 0,
            'segments': [(position_size, price)],
            'first_entry_price': price,
            'max_profit': 0,
            'trailing_activated': [],
            'trailing_peak': 0,
            'last_add_time': None,
            'initial_balance_snapshot': self.balance
        }
        
        self.positions.append(position)
        
        metrics = self.get_current_capital_metrics()
        print(f"📈 开仓: 价格${price:.2f}, 方向{position_type}")
        print(f"  当前资金: ${metrics['current_balance']:.2f}")
        print(f"  开仓保证金: ${margin:.2f}")
        print(f"  止损金额: ${stop_loss_amount:.2f}")
        
        return True
    
    def should_add_position(self, current_price, position):
        """加仓条件判断"""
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
        position['last_add_time'] = datetime.now()
        
        metrics = self.get_current_capital_metrics()
        print(f"  🎯 第{position['pyramid_count']}次加仓: 价格${current_price:.2f}")
        print(f"    加仓保证金: ${add_margin:.2f}")
        print(f"    当前总保证金: ${position['margin']:.2f}")
        
        return True
    
    def calculate_position_profit(self, position, current_price):
        """计算仓位总盈利"""
        total_profit = 0
        for quantity, entry_price in position['segments']:
            if position['type'] == "long":
                segment_profit = (current_price - entry_price) * quantity
            else:  # short
                segment_profit = (entry_price - current_price) * quantity
            total_profit += segment_profit
        return total_profit
    
    def check_trailing_stop(self, position, current_price):
        """追踪止盈检查"""
        current_profit = self.calculate_position_profit(position, current_price)
        total_margin = position['margin']
        profit_pct = current_profit / total_margin if total_margin > 0 else 0
        
        # 检查追踪止盈触发
        for trigger_level, drawdown_pct in self.trailing_stop_levels.items():
            if profit_pct >= trigger_level and trigger_level not in position['trailing_activated']:
                position['trailing_activated'].append(trigger_level)
                position['trailing_peak'] = current_profit
                print(f"    🔔 触发{trigger_level*100}%追踪止盈, 回撤{drawdown_pct*100}%平仓")
        
        # 检查是否触发追踪止损
        if position['trailing_activated']:
            current_max_drawdown = 0
            for level in position['trailing_activated']:
                drawdown_pct = self.trailing_stop_levels[level]
                level_peak = position['trailing_peak'] * (level / max(position['trailing_activated']))
                current_drawdown = (position['trailing_peak'] - current_profit) / level_peak if level_peak > 0 else 0
                
                if current_drawdown >= drawdown_pct:
                    return "trailing_stop"
        
        return None
    
    def check_consolidation_exit(self, position, current_time):
        """横盘退出检查"""
        if position['pyramid_count'] < self.consolidation_start_after:
            return None
            
        current_profit = self.calculate_position_profit(position, current_price)
        if current_profit <= 0:
            return None
            
        if position['last_add_time'] is None:
            return None
            
        time_since_last_add = (current_time - position['last_add_time']).total_seconds() / 3600
        
        if time_since_last_add >= self.consolidation_exit_hours:
            return "consolidation_exit"
        
        return None
    
    def check_loss_limit(self, position, current_price):
        """动态金额止损检查"""
        current_profit = self.calculate_position_profit(position, current_price)
        
        if current_profit <= -position['stop_loss_amount']:
            return "loss_limit"
        
        return None
    
    def check_exit_conditions(self, position, current_price, current_time):
        """检查所有退出条件"""
        # 1. 金额止损
        exit_reason = self.check_loss_limit(position, current_price)
        if exit_reason:
            return exit_reason
        
        # 2. 追踪止盈
        exit_reason = self.check_trailing_stop(position, current_price)
        if exit_reason:
            return exit_reason
        
        # 3. 横盘退出
        exit_reason = self.check_consolidation_exit(position, current_time)
        if exit_reason:
            return exit_reason
        
        return None
    
    def close_position(self, position, current_price, exit_reason):
        """平仓"""
        profit = self.calculate_position_profit(position, current_price)
        self.balance += profit
        
        # 记录交易
        trade = {
            'type': position['type'],
            'entry_price': position['first_entry_price'],
            'exit_price': current_price,
            'size': position['size'],
            'profit': profit,
            'pyramid_count': position['pyramid_count'],
            'exit_reason': exit_reason,
            'balance_before': position['initial_balance_snapshot'],
            'balance_after': self.balance
        }
        self.trades.append(trade)
        
        # 移除仓位
        self.positions.remove(position)
        
        profit_color = "💰" if profit > 0 else "💸"
        print(f"  {profit_color} 平仓[{exit_reason}]: 价格${current_price:.2f}, 盈亏${profit:.2f}")
        print(f"    资金变化: ${position['initial_balance_snapshot']:.2f} → ${self.balance:.2f}")
    
    def run_backtest(self, data):
        """运行回测"""
        print("🚀 运行动态资金管理策略")
        print("=" * 50)
        
        for i in range(len(data)):
            current_price = data['close'].iloc[i]
            current_time = data.index[i] if hasattr(data.index, 'iloc') else datetime.now()
            
            # 检查现有仓位
            for position in self.positions[:]:
                # 检查加仓条件
                self.add_position(current_price, position)
                
                # 检查退出条件
                exit_reason = self.check_exit_conditions(position, current_price, current_time)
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
                'final_balance': self.balance
            }
        
        wins = [t for t in self.trades if t['profit'] > 0]
        losses = [t for t in self.trades if t['profit'] <= 0]
        
        total_profit = sum(t['profit'] for t in wins)
        total_loss = abs(sum(t['profit'] for t in losses))
        
        win_rate = len(wins) / len(self.trades)
        profit_factor = total_profit / total_loss if total_loss > 0 else float('inf')
        
        avg_win = np.mean([t['profit'] for t in wins]) if wins else 0
        avg_loss = np.mean([t['profit'] for t in losses]) if losses else 0
        
        total_return = (self.balance - self.initial_balance) / self.initial_balance * 100
        
        return {
            'total_return': total_return,
            'total_trades': len(self.trades),
            'win_rate': win_rate,
            'profit_factor': profit_factor,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'final_balance': self.balance,
            'trades': self.trades
        }

# 测试动态资金管理策略
def test_dynamic_strategy():
    # 生成测试数据
    np.random.seed(42)
    dates = pd.date_range(start='2024-01-01', end='2024-01-15', freq='H')
    n = len(dates)
    
    # 模拟价格数据
    prices = [50000]
    trend = 0.0002
    for i in range(1, n):
        change = trend + np.random.normal(0, 0.002)
        new_price = prices[-1] * (1 + change)
        prices.append(max(new_price, 1000))
    
    data = pd.DataFrame({
        'close': prices,
        'high': [p * (1 + abs(np.random.normal(0, 0.0005))) for p in prices],
        'low': [p * (1 - abs(np.random.normal(0, 0.0005))) for p in prices]
    }, index=dates)
    
    # 计算移动平均
    data['MA_10'] = data['close'].rolling(10).mean()
    data['MA_50'] = data['close'].rolling(50).mean()
    
    # 运行策略
    strategy = CompleteDynamicStrategy()
    results = strategy.run_backtest(data)
    
    print("\n📊 动态资金策略表现:")
    print(f"  初始资金: ${strategy.initial_balance:.2f}")
    print(f"  最终资金: ${results['final_balance']:.2f}")
    print(f"  总收益率: {results['total_return']:.2f}%")
    print(f"  交易次数: {results['total_trades']}")
    print(f"  胜率: {results['win_rate']:.1%}")
    print(f"  盈亏比: {results['profit_factor']:.2f}")
    
    # 显示资金变化
    if results['trades']:
        print(f"\n💰 资金变化轨迹:")
        for i, trade in enumerate(results['trades'][:5]):  # 显示前5笔
            change = trade['balance_after'] - trade['balance_before']
            change_pct = (change / trade['balance_before']) * 100
            print(f"  交易{i+1}: ${trade['balance_before']:.2f} → ${trade['balance_after']:.2f} ({change_pct:+.2f}%)")

if __name__ == "__main__":
    test_dynamic_strategy()
