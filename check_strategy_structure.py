"""
检查策略文件的实际结构
"""

import fixed_multi_coin_strategy_enhanced as strategy

print("🔍 策略文件结构分析")
print("=" * 50)

# 检查所有属性
print("📋 所有公共属性和方法:")
for attr in dir(strategy):
    if not attr.startswith('_'):
        print(f"  - {attr}")

print("\n🎯 策略类详细信息:")
if hasattr(strategy, 'FixedMultiCoinStrategyEnhanced'):
    cls = strategy.FixedMultiCoinStrategyEnhanced
    print(f"✅ 找到主策略类: FixedMultiCoinStrategyEnhanced")
    
    # 检查类的方法
    print("\n📋 策略类方法:")
    methods = [method for method in dir(cls) if not method.startswith('_')]
    for method in methods:
        print(f"  - {method}")
        
    # 实例化测试
    print("\n🔧 实例化测试:")
    try:
        instance = cls()
        print(f"✅ 实例化成功")
        print(f"💰 初始资金: {getattr(instance, 'balance', '未知')}")
        print(f"📊 仓位管理: {hasattr(instance, 'calculate_position_size')}")
        print(f"🎯 开仓条件: {hasattr(instance, 'should_open_position')}")
    except Exception as e:
        print(f"❌ 实例化失败: {e}")
else:
    print("❌ 未找到 FixedMultiCoinStrategyEnhanced 类")

print("\n💡 导入建议:")
print("使用: from fixed_multi_coin_strategy_enhanced import FixedMultiCoinStrategyEnhanced")
