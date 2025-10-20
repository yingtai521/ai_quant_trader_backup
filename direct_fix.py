#!/usr/bin/env python3
"""
直接修复第536行的缩进问题
"""

# 读取文件
with open('fixed_multi_coin_strategy_enhanced.py', 'r') as f:
    lines = f.readlines()

# 修复第536行（索引535）
if len(lines) > 535:
    # 找到有问题的行
    problem_line = lines[535]
    print(f"修复前: {repr(problem_line)}")
    
    # 确保正确的缩进（8个空格）
    lines[535] = '                print("     价格: ${:.4f} | 置信度: {:.1%}".format(trade["price"], trade["confidence"]))\n'
    print(f"修复后: {repr(lines[535])}")

# 写入修复后的文件
with open('fixed_multi_coin_strategy_enhanced.py', 'w') as f:
    f.writelines(lines)

print("第536行缩进已修复")
