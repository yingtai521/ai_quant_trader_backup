import sys
import os
sys.path.append(os.path.dirname(__file__))

print("🔍 检查开仓过滤器配置...")
print("==================================================")

try:
    import config
    print("✅ 成功加载config.py")
    
    if hasattr(config, 'ENTRY_FILTERS_CONFIG'):
        filters_config = config.ENTRY_FILTERS_CONFIG
        print("📋 开仓过滤器配置:")
        
        for filter_type, params in filters_config.items():
            print(f"\n🎯 {filter_type.upper()} 过滤器:")
            for key, value in params.items():
                print(f"   {key}: {value}")
    else:
        print("❌ 没有找到 ENTRY_FILTERS_CONFIG")
        
    print(f"\n📊 策略配置:")
    if hasattr(config, 'STRATEGY_CONFIG'):
        for key, value in config.STRATEGY_CONFIG.items():
            print(f"   {key}: {value}")
            
except Exception as e:
    print(f"❌ 检查配置失败: {e}")

# 创建测试数据来验证过滤器
print(f"\n🎯 创建测试数据验证过滤器...")
import pandas as pd
import numpy as np

# 创建理想的开仓条件数据
dates = pd.date_range(start='2024-01-01', periods=100, freq='5min')
prices = np.linspace(50000, 52000, 100)  # 稳定上涨

test_data = pd.DataFrame({
    'open': prices * 0.999,
    'high': prices * 1.001,
    'low': prices * 0.999,
    'close': prices,
    'volume': np.ones(100) * 1000
}, index=dates)

print(f"📊 测试数据:")
print(f"   数据长度: {len(test_data)}")
print(f"   价格趋势: 稳定上涨 ${test_data['close'].iloc[0]:.2f} -> ${test_data['close'].iloc[-1]:.2f}")
print(f"   成交量: 稳定")

# 测试过滤器
try:
    from ai_strategy import AIStrategy
    from entry_filters import EntryFilters
    
    class MockTradeEngine:
        def __init__(self):
            self.positions = []
            self.balance = 10000
            self.config = type('Config', (), {})()
    
    mock_engine = MockTradeEngine()
    strategy = AIStrategy(mock_engine)
    filters = EntryFilters()
    
    current_price = test_data['close'].iloc[-1]
    
    print(f"\n🔍 在理想条件下测试过滤器:")
    ai_signal = strategy.should_open_position(test_data, current_price)
    filter_signal = filters.check_all_filters(test_data, current_price)
    
    print(f"   AIStrategy.should_open_position: {ai_signal}")
    print(f"   EntryFilters.check_all_filters: {filter_signal}")
    
    if not ai_signal or not filter_signal:
        print(f"\n❌ 即使在理想条件下也没有开仓信号!")
        print(f"💡 这说明开仓条件确实过于严格")
        print(f"🎯 需要立即调整过滤器的阈值参数")
    else:
        print(f"\n✅ 理想条件下有开仓信号")
        print(f"💡 问题可能在于真实市场数据不满足条件")
        
except Exception as e:
    print(f"❌ 测试失败: {e}")
