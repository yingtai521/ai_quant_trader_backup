#!/usr/bin/env python3
"""
检查当前策略文件中的实际参数设置
"""

def check_actual_parameters():
    filename = "fixed_multi_coin_strategy.py"
    
    print("🔍 检查当前策略文件参数")
    print("=" * 50)
    
    with open(filename, 'r') as f:
        content = f.read()
    
    # 查找关键参数行
    lines = content.split('\n')
    
    print("📊 关键参数行:")
    for i, line in enumerate(lines):
        if any(keyword in line for keyword in ['volatility', 'confidence', '0.5', '0.55', '0.7']):
            if '#' not in line or 'volatility' in line:  # 显示包含volatility的注释行
                print(f"第{i+1:3d}行: {line.strip()}")
    
    # 特别检查窄幅震荡过滤条件
    print("\n🎯 窄幅震荡过滤条件:")
    for i, line in enumerate(lines):
        if 'volatility <' in line:
            print(f"第{i+1}行: {line.strip()}")

check_actual_parameters()
