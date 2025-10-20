#!/usr/bin/env python3
"""
测试横盘退出机制
"""

from fixed_multi_coin_strategy_enhanced import FixedMultiCoinStrategyEnhanced

# 创建策略实例
strategy = FixedMultiCoinStrategyEnhanced()

# 模拟测试横盘退出
current_time = 1609459200  # 固定时间戳
print("测试横盘退出机制:")
print("1. 检查方法是否存在:", hasattr(strategy, 'check_consolidation_exit'))
print("2. 检查计时器属性:", hasattr(strategy, 'consolidation_timers'))

# 模拟加仓2次后的情况
class MockPosition:
    def __init__(self):
        self.entry_price = 100
        self.add_count = 2

# 模拟持仓
strategy.positions = {'BTCUSDT': [MockPosition()]}

# 测试横盘退出检查
result = strategy.check_consolidation_exit('BTCUSDT', 105, current_time + 3601)  # 浮盈且超过1小时
print("3. 横盘退出检查结果:", result)

print("横盘退出机制测试完成！")
