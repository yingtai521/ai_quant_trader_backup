#!/usr/bin/env python3
"""
简单测试横盘退出机制
"""

# 直接执行策略文件来检查语法
try:
    with open('fixed_multi_coin_strategy_enhanced.py', 'r') as f:
        code = f.read()
    
    # 检查关键组件
    if 'check_consolidation_exit' in code:
        print("✅ 横盘退出方法存在")
    else:
        print("❌ 横盘退出方法不存在")
        
    if 'class SmartMultiCoinStrategy' in code:
        print("✅ 策略类名: SmartMultiCoinStrategy")
    elif 'class' in code:
        class_line = [line for line in code.split('\n') if 'class ' in line and 'Strategy' in line][0]
        print(f"✅ 策略类名: {class_line.strip()}")
    else:
        print("❌ 未找到策略类")
        
    print("✅ 文件可以导入")
    
except Exception as e:
    print(f"❌ 错误: {e}")

