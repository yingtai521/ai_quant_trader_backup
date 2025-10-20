#!/usr/bin/env python3
# 修复第405行的语法错误

with open('fixed_multi_coin_strategy_enhanced.py', 'r') as f:
    lines = f.readlines()

# 修复第405行（索引404）
if len(lines) > 404:
    # 修复f-string中的引号问题
    lines[404] = '                print(f"📊 波动率: {volatility:.2f}% | 布林带宽度: {bb[\\\"bandwidth\\\"]:.2f}% | 位置: {bb[\\\"position\\\"]:.2f}")\n'

with open('fixed_multi_coin_strategy_enhanced.py', 'w') as f:
    f.writelines(lines)

print("语法错误已修复")
