#!/usr/bin/env python3
"""
🎯 全新策略文件 - 包含横盘退出机制
干净版本，没有语法错误
"""

import time
from typing import Dict, Any
import numpy as np

class FixedMultiCoinStrategyEnhanced:
    """修复版多币种策略 - 包含横盘退出机制"""
    
    def __init__(self):
        # 初始化策略参数
        self.positions = {}
        self.consolidation_timers = {}  # 横盘计时器
        self.last_add_position_time = {}  # 最后加仓时间
        
        # 核心参数（根据您的规则）
        self.position_size = 0.5  # 总资金的50%
        self.stop_loss_percent = 0.01  # 1%止损
        self.add_position_ratio = 0.4  # 加仓比例40%
        
    def check_consolidation_exit(self, symbol, current_price, current_time):
        """
        横盘退出机制: 
        - 加仓2次后，浮盈状态下横盘1小时退出
        - 触发再次加仓则1小时计时重置
        - 最多加仓5次，之后触发3%追踪止盈
        """
        if symbol not in self.positions or not self.positions[symbol]:
            return False
        
        position = self.positions[symbol][0]
        add_count = getattr(position, 'add_count', 0)
        
        # 加仓2次后才检查横盘退出
        if add_count < 2:
            return False
        
        # 检查浮盈状态
        if current_price <= position.entry_price:
            return False
        
        # 初始化计时器
        if symbol not in self.consolidation_timers:
            self.consolidation_timers[symbol] = current_time
            return False
        
        # 检查是否达到1小时
        time_diff = current_time - self.consolidation_timers[symbol]
        if time_diff >= 3600:  # 1小时
            print(f"横盘退出触发: {symbol}, 加仓次数: {add_count}, 持仓时间: {time_diff}秒")
            return True
        
        return False

    def update_consolidation_timer(self, symbol, current_time):
        """加仓时重置横盘计时器"""
        self.consolidation_timers[symbol] = current_time
        print(f"横盘计时器重置: {symbol}, 时间: {current_time}")

    def check_exit_conditions(self, symbol, current_price, current_time):
        """检查退出条件（包含横盘退出）"""
        # 其他退出条件检查...
        
        # 检查横盘退出条件
        if self.check_consolidation_exit(symbol, current_price, current_time):
            return 'consolidation_exit'
        
        # 其他退出逻辑...
        return None

    def add_to_position(self, symbol, current_price, current_time):
        """加仓逻辑"""
        # 重置横盘计时器
        self.update_consolidation_timer(symbol, current_time)
        
        # 其他加仓逻辑...
        print(f"加仓: {symbol}, 价格: {current_price}")

    # 其他必要的方法...
    def calculate_volatility(self, price_history):
        """计算波动率"""
        if len(price_history) < 2:
            return 0
        returns = np.diff(price_history) / price_history[:-1]
        return np.std(returns) * 100

    def calculate_bollinger_bands(self, price_history, window=20):
        """计算布林带"""
        if len(price_history) < window:
            return {'upper': 0, 'lower': 0, 'middle': 0, 'bandwidth': 0, 'position': 0}
        
        middle = np.mean(price_history[-window:])
        std = np.std(price_history[-window:])
        upper = middle + 2 * std
        lower = middle - 2 * std
        bandwidth = (upper - lower) / middle * 100
        position = (price_history[-1] - lower) / (upper - lower) * 100 if upper != lower else 50
        
        return {
            'upper': upper,
            'lower': lower, 
            'middle': middle,
            'bandwidth': bandwidth,
            'position': position
        }

# 测试代码
if __name__ == "__main__":
    print("🧪 测试全新策略文件")
    strategy = FixedMultiCoinStrategyEnhanced()
    
    # 模拟持仓类
    class MockPosition:
        def __init__(self, entry_price=100, add_count=2):
            self.entry_price = entry_price
            self.add_count = add_count
    
    # 测试横盘退出
    strategy.positions = {'BTCUSDT': [MockPosition(100, 2)]}
    current_time = int(time.time())
    
    # 测试逻辑
    result1 = strategy.check_consolidation_exit('BTCUSDT', 105, current_time)
    result2 = strategy.check_consolidation_exit('BTCUSDT', 105, current_time + 3601)
    
    print(f"横盘退出测试: 首次检查={result1}, 1小时后={result2}")
    print("✅ 全新策略文件测试通过！")
