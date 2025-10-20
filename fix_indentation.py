#!/usr/bin/env python3
"""
修复第536行的缩进错误
"""

with open('fixed_multi_coin_strategy_enhanced.py', 'r') as f:
    lines = f.readlines()

# 修复第536行（索引535）的缩进
if len(lines) > 535:
    # 确保正确的缩进
    lines[535] = '                print("     价格: ${:.4f} | 置信度: {:.1%}".format(trade["price"], trade["confidence"]))\n'

with open('fixed_multi_coin_strategy_enhanced.py', 'w') as f:
    f.writelines(lines)

print("第536行缩进已修复")
