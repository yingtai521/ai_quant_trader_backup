import sys
import os
import inspect

print("🔍 深度诊断AI策略问题")
print("==================================================")

try:
    # 动态导入并检查方法
    from ai_strategy import AIStrategy
    from entry_filters import EntryFilters
    
    print("✅ 模块导入成功")
    
    # 检查AIStrategy方法
    print(f"\n🎯 AIStrategy 方法检查:")
    strategy_methods = [m for m in dir(AIStrategy) if not m.startswith('_')]
    for method in strategy_methods:
        print(f"   - {method}")
        
    # 检查EntryFilters方法  
    print(f"\n🎯 EntryFilters 方法检查:")
    filter_methods = [m for m in dir(EntryFilters) if not m.startswith('_')]
    for method in filter_methods:
        print(f"   - {method}")
    
    # 创建实例测试
    print(f"\n🔧 创建实例测试...")
    
    class MockEngine:
        def __init__(self):
            self.positions = []
            self.balance = 10000
            
    mock_engine = MockEngine()
    strategy = AIStrategy(mock_engine)
    filters = EntryFilters()
    
    # 创建测试数据
    import pandas as pd
    import numpy as np
    
    dates = pd.date_range(start='2024-01-01', periods=100, freq='5min')
    prices = np.linspace(50000, 52000, 100)
    
    test_data = pd.DataFrame({
        'open': prices * 0.999,
        'high': prices * 1.001, 
        'low': prices * 0.999,
        'close': prices,
        'volume': np.ones(100) * 1000
    }, index=dates)
    
    current_price = test_data['close'].iloc[-1]
    
    print(f"📊 测试数据: {len(test_data)}条, 当前价格: ${current_price:.2f}")
    
    # 测试should_open_position
    print(f"\n🧪 测试 should_open_position...")
    try:
        ai_result = strategy.should_open_position(test_data, current_price)
        print(f"   ✅ AI策略结果: {ai_result}")
    except Exception as e:
        print(f"   ❌ AI策略错误: {e}")
        
    # 测试check_all_filters
    print(f"🧪 测试 check_all_filters...")
    try:
        filter_result = filters.check_all_filters(test_data, current_price)
        print(f"   ✅ 过滤器结果: {filter_result}")
    except Exception as e:
        print(f"   ❌ 过滤器错误: {e}")
        
    # 如果两者都成功，测试组合
    print(f"🧪 测试组合条件...")
    try:
        ai_result = strategy.should_open_position(test_data, current_price)
        filter_result = filters.check_all_filters(test_data, current_price)
        combined = ai_result and filter_result
        print(f"   🎯 组合结果: AI={ai_result}, Filter={filter_result}, Combined={combined}")
    except Exception as e:
        print(f"   ❌ 组合测试错误: {e}")
        
except Exception as e:
    print(f"❌ 诊断失败: {e}")
    import traceback
    traceback.print_exc()

print(f"\n💡 诊断建议:")
print("   如果AI策略返回False，检查 should_open_position 方法逻辑")
print("   如果过滤器返回False，检查各个子过滤器的条件")
print("   如果出现参数错误，确保方法签名正确")
