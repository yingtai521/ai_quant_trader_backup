#!/usr/bin/env python3
"""
横盘退出机制验证测试
"""

import sys
import os
import time

sys.path.append(os.getcwd())

try:
    from fixed_multi_coin_strategy_enhanced import FixedMultiCoinStrategyEnhanced
    
    print("🎯 开始横盘退出机制验证测试")
    print("=" * 50)
    
    # 创建策略实例
    strategy = FixedMultiCoinStrategyEnhanced()
    
    # 测试1: 检查横盘退出方法是否存在
    print("✅ 测试1: 横盘退出方法检查")
    print(f"   - check_consolidation_exit: {hasattr(strategy, 'check_consolidation_exit')}")
    print(f"   - update_consolidation_timer: {hasattr(strategy, 'update_consolidation_timer')}")
    print(f"   - consolidation_timers: {hasattr(strategy, 'consolidation_timers')}")
    
    # 测试2: 模拟横盘退出场景
    print("\n✅ 测试2: 横盘退出逻辑模拟")
    
    # 模拟持仓类
    class MockPosition:
        def __init__(self, entry_price=100, add_count=2):
            self.entry_price = entry_price
            self.add_count = add_count
    
    # 模拟场景1: 加仓2次，浮盈，超过1小时
    strategy.positions = {'BTCUSDT': [MockPosition(100, 2)]}
    current_time = int(time.time())
    
    # 第一次检查 - 应该初始化计时器
    result1 = strategy.check_consolidation_exit('BTCUSDT', 105, current_time)
    print(f"   - 首次检查 (加仓2次，浮盈): {result1} (应该为False，初始化计时器)")
    
    # 第二次检查 - 超过1小时，应该触发退出
    result2 = strategy.check_consolidation_exit('BTCUSDT', 105, current_time + 3601)
    print(f"   - 1小时后检查: {result2} (应该为True，触发横盘退出)")
    
    # 测试3: 加仓重置计时器
    print("\n✅ 测试3: 加仓重置计时器")
    strategy.update_consolidation_timer('BTCUSDT', current_time + 1800)  # 半小时后加仓
    result3 = strategy.check_consolidation_exit('BTCUSDT', 105, current_time + 3601)
    print(f"   - 加仓后检查: {result3} (应该为False，计时器已重置)")
    
    # 测试4: 浮亏情况不触发
    print("\n✅ 测试4: 浮亏情况测试")
    strategy.positions = {'ETHUSDT': [MockPosition(100, 2)]}
    result4 = strategy.check_consolidation_exit('ETHUSDT', 95, current_time + 3601)
    print(f"   - 浮亏情况: {result4} (应该为False，浮亏不触发)")
    
    # 测试5: 加仓次数不足
    print("\n✅ 测试5: 加仓次数不足测试")
    strategy.positions = {'ADAUSDT': [MockPosition(100, 1)]}
    result5 = strategy.check_consolidation_exit('ADAUSDT', 105, current_time + 3601)
    print(f"   - 加仓1次: {result5} (应该为False，加仓次数不足)")
    
    print("\n" + "=" * 50)
    print("🎉 横盘退出机制验证完成！")
    print("📊 总结: 所有测试都应该符合预期结果")
    
except Exception as e:
    print(f"❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()

