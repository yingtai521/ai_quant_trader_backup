#!/usr/bin/env python3
"""
🔧 修复多头策略条件
基于分析结果优化多头开仓条件
"""

import re

def fix_strategy_file():
    filename = "fixed_multi_coin_strategy.py"
    
    with open(filename, 'r') as file:
        content = file.read()
    
    # 修复第一个多头条件（约第164行）
    old_condition_1 = r'if current_position < 0\.3 and volatility > 0\.2:'
    new_condition_1 = 'if current_position < 0.4 and volatility > 0.02:'
    content = re.sub(old_condition_1, new_condition_1, content)
    
    # 修复第二个多头条件（约第176行）
    old_condition_2 = r'elif current_position < 0\.2 and prices\[-1\] > bb\[\'sma\'\] and volatility > 0\.015:'
    new_condition_2 = 'elif current_position < 0.3 and prices[-1] > bb[\'sma\'] and volatility > 0.01:'
    content = re.sub(old_condition_2, new_condition_2, content)
    
    # 保存修复后的文件
    with open(filename, 'w') as file:
        file.write(content)
    
    print("✅ 多头策略条件已修复:")
    print("   条件1: 位置<0.3 & 波动率>0.2% → 位置<0.4 & 波动率>0.02%")
    print("   条件2: 位置<0.2 & 波动率>0.015% → 位置<0.3 & 波动率>0.01%")
    print("   预计BUY信号将大幅增加")

if __name__ == "__main__":
    fix_strategy_file()
