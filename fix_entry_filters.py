import sys
import os

print("🔧 修复 entry_filters.py 中的配置问题")
print("==================================================")

# 读取 entry_filters.py 内容
try:
    with open('entry_filters.py', 'r') as f:
        content = f.read()
    
    print("📋 找到的配置问题:")
    
    # 检查缺失的配置项
    if "short_term_enhance" in content:
        print("❌ 问题: 代码引用了 'short_term_enhance' 配置，但 config.py 中不存在")
        
        # 显示具体问题行
        lines = content.split('\n')
        problem_lines = []
        for i, line in enumerate(lines):
            if 'short_term_enhance' in line:
                problem_lines.append((i+1, line.strip()))
                print(f"   第 {i+1} 行: {line.strip()}")
    
    # 提供修复方案
    print(f"\n🎯 修复方案:")
    print("   方案1: 在 config.py 中添加 short_term_enhance 配置")
    print("   方案2: 修改 entry_filters.py 移除对 short_term_enhance 的依赖")
    print("   方案3: 使用默认值替代缺失的配置")
    
    # 创建修复版本
    print(f"\n🛠️ 创建修复版本...")
    
    # 方案1: 添加缺失配置到 config.py
    config_fix = '''
# 在 config.py 的 ENTRY_FILTERS_CONFIG 中添加以下配置:
'short_term_enhance': {
    'min_signal_strength': 0.5,
    'max_daily_trades': 10,
    'cooling_period': 5
},
'''
    
    # 方案2: 创建修复版的 entry_filters
    fixed_content = content
    replacements = {
        "self.config['short_term_enhance']['min_signal_strength']": "0.5",
        "self.config['short_term_enhance']['max_daily_trades']": "10", 
        "self.config['short_term_enhance']['cooling_period']": "5"
    }
    
    for old, new in replacements.items():
        fixed_content = fixed_content.replace(old, new)
    
    with open('entry_filters_fixed.py', 'w') as f:
        f.write(fixed_content)
    
    print("✅ 已创建 entry_filters_fixed.py")
    print("💡 使用命令: cp entry_filters_fixed.py entry_filters.py 来替换原文件")
    
    # 创建测试修复的脚本
    test_fix_code = '''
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
'''
    
    with open('test_fix.py', 'w') as f:
        f.write(test_fix_code)
    
    print("✅ 已创建 test_fix.py")
    print("💡 运行: python3 test_fix.py 来测试修复")
    
except Exception as e:
    print(f"❌ 修复失败: {e}")
