#!/usr/bin/env python3
"""
测试横盘退出机制是否被正确整合
"""

import sys
import os
sys.path.append(os.getcwd())

try:
    from fixed_multi_coin_strategy_enhanced import FixedMultiCoinStrategyEnhanced
    
    print("🎯 测试横盘退出机制整合")
    print("=" * 50)
    
    # 创建策略实例
    strategy = FixedMultiCoinStrategyEnhanced()
    
    # 检查整合情况
    print("✅ 检查方法整合:")
    print(f"   - check_consolidation_exit 方法: {hasattr(strategy, 'check_consolidation_exit')}")
    print(f"   - update_consolidation_timer 方法: {hasattr(strategy, 'update_consolidation_timer')}")
    
    # 检查check_exit_conditions方法是否包含横盘退出
    import inspect
    source = inspect.getsource(strategy.check_exit_conditions)
    if "check_consolidation_exit" in source:
        print("✅ check_exit_conditions 方法已整合横盘退出检查")
    else:
        print("❌ check_exit_conditions 方法未整合横盘退出检查")
    
    # 检查add_to_position方法是否包含计时器重置
    source = inspect.getsource(strategy.add_to_position)
    if "update_consolidation_timer" in source:
        print("✅ add_to_position 方法已整合计时器重置")
    else:
        print("❌ add_to_position 方法未整合计时器重置")
    
    print("\n" + "=" * 50)
    print("🎉 横盘退出机制整合测试完成！")
    
except Exception as e:
    print(f"❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()

