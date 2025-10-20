
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os

sys.path.append(os.path.dirname(__file__))

print("🎯 测试修复后的策略...")

try:
    # 使用修复后的过滤器
    from entry_filters_fixed import EntryFilters
    
    # 创建测试数据
    dates = pd.date_range(start='2024-01-01', periods=100, freq='5min')
    prices = np.linspace(50000, 52000, 100)
    
    test_data = pd.DataFrame({
        'open': prices * 0.999,
        'high': prices * 1.001,
        'low': prices * 0.999,
        'close': prices,
        'volume': np.ones(100) * 1000
    }, index=dates)
    
    filters = EntryFilters()
    current_price = test_data['close'].iloc[-1]
    
    result = filters.check_all_filters(test_data, current_price)
    print(f"✅ 修复成功! check_all_filters 返回: {result}")
    
    # 测试各个子过滤器
    print(f"🔍 测试各个过滤器:")
    if hasattr(filters, 'check_trend_filter'):
        trend = filters.check_trend_filter(test_data, current_price)
        print(f"   Trend Filter: {trend}")
        
    if hasattr(filters, 'check_momentum_filter'):
        momentum = filters.check_momentum_filter(test_data, current_price)
        print(f"   Momentum Filter: {momentum}")
        
    print("🎉 修复完成! 现在可以重新运行您的AI策略回测了")
    
except Exception as e:
    print(f"❌ 修复测试失败: {e}")
