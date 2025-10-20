#!/usr/bin/env python3
"""
立即更新主策略文件，应用所有正确参数
"""

import re

def update_strategy_file():
    # 读取主策略文件
    with open('test_exact_strategy_fixed.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    print("🔧 开始更新主策略文件...")
    
    # 1. 更新类定义，添加动态资金管理
    class_pattern = r'class (\w+).*?:'
    class_match = re.search(class_pattern, content)
    if class_match:
        class_name = class_match.group(1)
        print(f"✅ 找到策略类: {class_name}")
    
    # 2. 更新 __init__ 方法中的参数
    init_pattern = r'def __init__\(self[^)]*\):'
    init_match = re.search(init_pattern, content)
    
    if init_match:
        # 在 __init__ 方法中添加正确的参数
        new_params = '''
        # 动态资金管理参数
        self.first_position_ratio = 0.005  # 0.5% 动态计算
        self.max_loss_per_trade = 0.01     # 1% 动态计算
        self.add_position_ratio = 0.4      # 固定比例
        
        # 加仓参数 - 修正版本
        self.pyramid_levels = [0.005, 0.01, 0.015, 0.02, 0.025]  # 0.5%, 1%, 1.5%, 2%, 2.5%
        self.max_pyramid = 5  # 最大5次加仓
        
        # 止盈参数 - 完全按照您的说明
        self.trailing_stop_levels = {
            0.03: 0.25,  # 3%盈利 → 回撤25%平仓
            0.07: 0.30   # 7%盈利 → 回撤30%平仓
        }
        
        # 横盘退出参数
        self.consolidation_start_after = 2  # 加仓2次后启动
        self.consolidation_exit_hours = 1   # 1小时无进展退出
        
        # 动态资金管理状态
        self.current_balance = self.initial_balance'''
        
        # 找到 __init__ 方法的位置并插入参数
        init_end = content.find(':', init_match.end()) + 1
        new_content = content[:init_end] + new_params + content[init_end:]
        content = new_content
        print("✅ 已更新 __init__ 方法参数")
    
    # 3. 更新 calculate_position_size 方法
    if 'def calculate_position_size(self, price):' in content:
        # 替换为动态资金计算方法
        new_calc_method = '''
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
        """动态计算仓位大小 - 基于当前总资金"""
        metrics = self.get_current_capital_metrics()
        margin = metrics['current_margin']
        position_value = margin * self.leverage
        position_size = position_value / price
        return position_size, margin, metrics['current_stop_loss']'''
        
        # 替换原有方法
        old_method_pattern = r'def calculate_position_size\(self, price\):.*?return.*?\n'
        content = re.sub(old_method_pattern, new_calc_method, content, flags=re.DOTALL)
        print("✅ 已更新仓位计算方法")
    
    # 4. 更新加仓大小计算方法
    if 'def calculate_add_position_size(self, current_profit, price):' in content:
        new_add_method = '''
    def calculate_add_position_size(self, price):
        """计算加仓大小 - 固定首仓的40%"""
        base_margin = self.current_balance * self.first_position_ratio
        add_margin = base_margin * self.add_position_ratio
        add_position_value = add_margin * self.leverage
        add_size = add_position_value / price
        return add_size, add_margin'''
        
        old_add_pattern = r'def calculate_add_position_size\(self[^)]*\).*?return.*?\n'
        content = re.sub(old_add_pattern, new_add_method, content, flags=re.DOTALL)
        print("✅ 已更新加仓计算方法")
    
    # 5. 更新开仓方法，添加动态资金记录
    if 'def open_position(self, price, position_type):' in content:
        # 在开仓方法中添加资金记录
        open_position_pattern = r'(def open_position\(self, price, position_type\):.*?position = \{)'
        replacement = r'\1\n            \"initial_balance_snapshot\": self.current_balance,  # 记录开仓时资金用于金额定损'
        content = re.sub(open_position_pattern, replacement, content, flags=re.DOTALL)
        print("✅ 已更新开仓方法")
    
    # 6. 更新止损检查方法
    if 'def check_stop_loss(self, current_price, entry_price, position_type):' in content:
        new_stop_loss_method = '''
    def check_loss_limit(self, position, current_price):
        """金额止损检查 - 每单最大亏损不超过开仓时总资金的1%"""
        current_profit = self.calculate_position_profit(position, current_price)
        
        # 使用开仓时计算的止损金额
        max_allowed_loss = position['initial_balance_snapshot'] * self.max_loss_per_trade
        
        if current_profit <= -max_allowed_loss:
            return "loss_limit"
        
        return None'''
        
        # 添加新的止损方法
        content += new_stop_loss_method
        print("✅ 已添加金额止损检查")
    
    # 7. 更新平仓方法，更新资金
    if 'def close_position(self, position, current_price, exit_reason):' in content:
        # 在平仓时更新当前资金
        close_pattern = r'(def close_position\(self, position, current_price, exit_reason\):.*?profit = .*?\n)'
        replacement = r'\1        self.current_balance += profit  # 更新当前总资金\n'
        content = re.sub(close_pattern, replacement, content, flags=re.DOTALL)
        print("✅ 已更新平仓资金管理")
    
    # 8. 添加追踪止盈和横盘退出方法
    new_methods = '''
    def check_trailing_stop(self, position, current_price):
        """追踪止盈检查 - 完全按照您的说明"""
        current_profit = self.calculate_position_profit(position, current_price)
        total_margin = position['margin']
        profit_pct = current_profit / total_margin if total_margin > 0 else 0
        
        # 初始化追踪状态
        if 'trailing_activated' not in position:
            position['trailing_activated'] = []
            position['trailing_peak'] = 0
        
        # 更新最大盈利
        if current_profit > position['trailing_peak']:
            position['trailing_peak'] = current_profit
        
        # 检查是否触发追踪止盈级别
        for trigger_level, drawdown_pct in self.trailing_stop_levels.items():
            if profit_pct >= trigger_level and trigger_level not in position['trailing_activated']:
                position['trailing_activated'].append(trigger_level)
                print(f"    🔔 触发{trigger_level*100}%追踪止盈, 回撤{drawdown_pct*100}%平仓")
        
        # 检查是否触发追踪止损
        if position['trailing_activated']:
            current_drawdown = position['trailing_peak'] - current_profit
            max_allowed_drawdown = position['trailing_peak'] * max([self.trailing_stop_levels[level] for level in position['trailing_activated']])
            
            if current_drawdown >= max_allowed_drawdown:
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
            
        if 'last_add_time' not in position or position['last_add_time'] is None:
            return None
            
        # 检查是否1小时内无加仓
        time_since_last_add = (current_time - position['last_add_time']).total_seconds() / 3600
        
        if time_since_last_add >= self.consolidation_exit_hours:
            return "consolidation_exit"
        
        return None
    '''
    
    content += new_methods
    print("✅ 已添加追踪止盈和横盘退出方法")
    
    # 9. 更新退出条件检查方法
    if 'def check_exit_conditions(self, position, current_price):' in content:
        new_exit_conditions = '''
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
        
        return None'''
        
        old_exit_pattern = r'def check_exit_conditions\(self[^)]*\).*?return.*?\n'
        content = re.sub(old_exit_pattern, new_exit_conditions, content, flags=re.DOTALL)
        print("✅ 已更新退出条件检查")
    
    # 10. 更新加仓条件方法
    if 'def should_add_position(self, current_price, position_type):' in content:
        new_add_condition = '''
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
            return price_decrease >= required_level'''
        
        old_add_condition_pattern = r'def should_add_position\(self[^)]*\).*?return.*?\n'
        content = re.sub(old_add_condition_pattern, new_add_condition, content, flags=re.DOTALL)
        print("✅ 已更新加仓条件判断")
    
    # 保存更新后的文件
    with open('test_exact_strategy_fixed.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("🎉 主策略文件更新完成！")
    return True

if __name__ == "__main__":
    update_strategy_file()
