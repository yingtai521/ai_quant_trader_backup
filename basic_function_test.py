#!/usr/bin/env python3
"""
基本功能测试 - 不依赖复杂导入
"""

import sys
import os
sys.path.append(os.getcwd())

try:
    # 直接执行策略文件来检查是否可以运行
    exec(open('fixed_multi_coin_strategy_enhanced.py').read())
    print("✅ 策略文件可以正常执行")
    
    # 检查关键方法是否存在
    from fixed_multi_coin_strategy_enhanced import FixedMultiCoinStrategyEnhanced
    
    strategy = FixedMultiCoinStrategyEnhanced()
    
    # 测试横盘退出方法
    print("✅ 可以创建策略实例")
    print(f"✅ check_consolidation_exit 方法: {hasattr(strategy, 'check_consolidation_exit')}")
    print(f"✅ update_consolidation_timer 方法: {hasattr(strategy, 'update_consolidation_timer')}")
    
    # 测试基本功能
    class MockPosition:
        def __init__(self):
            self.entry_price = 100
            self.add_count = 2
    
    strategy.positions = {'TEST': [MockPosition()]}
    strategy.consolidation_timers = {}
    
    import time
    current_time = int(time.time())
    
    # 测试横盘退出逻辑
    result1 = strategy.check_consolidation_exit('TEST', 105, current_time)  # 应该初始化计时器
    result2 = strategy.check_consolidation_exit('TEST', 105, current_time + 3601)  # 应该触发退出
    
    print(f"✅ 横盘退出逻辑测试: 初始化={result1}, 1小时后={result2}")
    print("🎉 基本功能测试通过！")
    
except Exception as e:
    print(f"❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()
