#!/usr/bin/env python3
"""
修复第535行的语法错误
"""

with open('fixed_multi_coin_strategy_enhanced.py', 'r') as f:
    lines = f.readlines()

# 修复第535行（索引534）
if len(lines) > 534:
    # 用简单的print语句替换有问题的f-string
    lines[534] = '        print("  {}. {} | {} | {} {} {}".format(i, trade["time"], trade["symbol"], action_icon, trade["action"].upper(), trade["size"]))\n'

with open('fixed_multi_coin_strategy_enhanced.py', 'w') as f:
    f.writelines(lines)

print("第535行已修复")
