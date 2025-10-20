#!/usr/bin/env python3
"""
分析当前策略文件中的具体参数设置
"""

def analyze_strategy_file():
    filename = "fixed_multi_coin_strategy.py"
    
    with open(filename, 'r') as f:
        content = f.read()
    
    print("🔍 当前策略参数分析")
    print("=" * 50)
    
    # 查找关键参数行
    key_lines = []
    for i, line in enumerate(content.split('\n')):
        if any(keyword in line for keyword in ['volatility', 'confidence', 'threshold', '0.5', '0.3', '0.7']):
            if 'def' not in line and 'import' not in line and 'class' not in line:
                key_lines.append((i+1, line.strip()))
    
    print("📊 关键参数设置:")
    for line_num, line in key_lines:
        print(f"  第{line_num}行: {line}")
    
    # 特别关注窄幅震荡过滤条件
    print("\n🎯 窄幅震荡过滤条件:")
    for line_num, line in key_lines:
        if 'volatility <' in line or '窄幅震荡' in line:
            print(f"  {line}")

analyze_strategy_file()
