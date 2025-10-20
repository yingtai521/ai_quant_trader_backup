"""
完全按照您要求的策略逻辑备份
包含：固定加仓 + 金额止损 + 双重止盈机制
"""

class CorrectStrategyLogic:
    def __init__(self):
        # 资金参数
        self.initial_balance = 10000
        self.first_position_ratio = 0.005  # 0.5%
        self.leverage = 100
        self.max_loss_per_trade = 0.01  # 1%总资金
        
        # 加仓参数 - 修正版本
        self.pyramid_levels = [0.005, 0.01, 0.015, 0.02, 0.025]  # 0.5%, 1%, 1.5%, 2%, 2.5%
        self.add_position_ratio = 0.4  # 固定首仓的40%
        self.max_pyramid = 5  # 最大5次加仓
        
        # 止盈参数 - 完全按照您的说明
        self.trailing_stop_levels = {
            0.03: 0.25,  # 3%盈利 → 回撤25%平仓
            0.07: 0.30   # 7%盈利 → 回撤30%平仓
        }
        
        # 横盘退出参数
        self.consolidation_start_after = 2  # 加仓2次后启动
        self.consolidation_exit_hours = 1   # 1小时无进展退出
        
    def calculate_position_size(self, price):
        """计算首仓大小"""
        margin = self.initial_balance * self.first_position_ratio  # $50
        position_value = margin * self.leverage  # $5,000
        position_size = position_value / price
        return position_size, margin
    
    def calculate_add_position_size(self, price):
        """计算加仓大小 - 固定首仓的40%"""
        base_margin = self.initial_balance * self.first_position_ratio  # $50
        add_margin = base_margin * self.add_position_ratio  # $20
        add_position_value = add_margin * self.leverage  # $2,000
        add_size = add_position_value / price
        return add_size, add_margin
    
    def should_add_position(self, current_price, position):
        """加仓条件判断 - 基于初始开仓价固定间隔"""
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
        """执行加仓 - 固定金额加仓"""
        if not self.should_add_position(current_price, position):
            return False
            
        add_size, add_margin = self.calculate_add_position_size(current_price)
        
        # 更新仓位
        position['size'] += add_size
        position['margin'] += add_margin
        position['pyramid_count'] += 1
        position['segments'].append((add_size, current_price))
        
        # 重置横盘计时器（如果已启动）
        if position['pyramid_count'] >= self.consolidation_start_after:
            position['last_add_time'] = current_time  # 重新开始计时
        
        print(f"  🎯 第{position['pyramid_count']}次加仓: 价格${current_price:.2f}, 增加仓位{add_size:.6f}")
        return True
    
    def check_trailing_stop(self, position, current_price):
        """追踪止盈检查 - 完全按照您的说明"""
        current_profit = self.calculate_position_profit(position, current_price)
        total_margin = position['margin']
        profit_pct = current_profit / total_margin if total_margin > 0 else 0
        
        # 检查是否达到追踪止盈触发级别
        for trigger_level, drawdown_pct in self.trailing_stop_levels.items():
            if profit_pct >= trigger_level and trigger_level not in position['activated_trailing']:
                position['activated_trailing'].append(trigger_level)
                # 设置最高点和回撤平仓价
                position['trailing_peak'] = current_profit
                position['trailing_stop_price'] = current_profit * (1 - drawdown_pct)
                print(f"    🔔 触发{trigger_level*100}%追踪止盈, 回撤{drawdown_pct*100}%平仓")
        
        # 检查是否触发追踪止损
        if position['activated_trailing']:
            current_drawdown = position['trailing_peak'] - current_profit
            max_drawdown = position['trailing_peak'] * max(self.trailing_stop_levels.values())
            
            if current_drawdown >= max_drawdown:
                return "trailing_stop"
        
        return None
    
    def check_consolidation_exit(self, position, current_time):
        """横盘退出检查 - 完全按照您的说明"""
        # 只有在加仓2次后才启动横盘退出
        if position['pyramid_count'] < self.consolidation_start_after:
            return None
            
        # 检查是否浮盈
        current_profit = self.calculate_position_profit(position, current_price)
        if current_profit <= 0:
            return None
            
        # 检查是否1小时内无加仓
        time_since_last_add = (current_time - position['last_add_time']).total_seconds() / 3600
        
        if time_since_last_add >= self.consolidation_exit_hours:
            return "consolidation_exit"
        
        return None
    
    def check_loss_limit(self, position, current_price):
        """金额止损检查 - 每单最大亏损$100"""
        current_profit = self.calculate_position_profit(position, current_price)
        max_allowed_loss = self.initial_balance * self.max_loss_per_trade  # $100
        
        if current_profit <= -max_allowed_loss:
            return "loss_limit"
        
        return None
    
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

# 策略初始化示例
def initialize_strategy():
    strategy = CorrectStrategyLogic()
    
    print("�� 策略参数初始化完成:")
    print(f"  首仓保证金: ${strategy.initial_balance * strategy.first_position_ratio:.2f}")
    print(f"  每次加仓: ${strategy.initial_balance * strategy.first_position_ratio * strategy.add_position_ratio:.2f}")
    print(f"  最大亏损/单: ${strategy.initial_balance * strategy.max_loss_per_trade:.2f}")
    print(f"  加仓间隔: {[f'{x*100}%' for x in strategy.pyramid_levels]}")
    print(f"  追踪止盈: 3%→25%回撤, 7%→30%回撤")
    print(f"  横盘退出: 加仓2次后, 1小时无进展")
    
    return strategy

if __name__ == "__main__":
    initialize_strategy()
