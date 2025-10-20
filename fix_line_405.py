#!/usr/bin/env python3
"""
完全重写第405行来修复语法错误
"""

with open('fixed_multi_coin_strategy_enhanced.py', 'r') as f:
    lines = f.readlines()

# 第405行（索引404）的完全修复
if len(lines) > 404:
    # 用简单的print语句替换有问题的f-string
    lines[404] = '                print("📊 波动率: {:.2f}% | 布林带宽度: {:.2f}% | 位置: {:.2f}".format(volatility, bb["bandwidth"], bb["position"]))\n'

with open('fixed_multi_coin_strategy_enhanced.py', 'w') as f:
    f.writelines(lines)

print("第405行已完全修复")
