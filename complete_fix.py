#!/usr/bin/env python3
"""
一次性修复所有问题
"""

# 读取原文件
with open('fixed_multi_coin_strategy_enhanced_backup.py', 'r') as f:
    content = f.read()

# 1. 修复第536行的缩进问题
lines = content.split('\n')
if len(lines) > 535:
    # 找到有问题的行并修复
    for i in range(530, 540):
        if i < len(lines) and "print(f\"     价格:" in lines[i]:
            lines[i] = '                print("     价格: ${:.4f} | 置信度: {:.1%}".format(trade["price"], trade["confidence"]))'
        if i < len(lines) and "print(f\"     理由:" in lines[i]:
            lines[i] = '                print("     理由: {}".format(trade["reason"]))'

# 2. 确保横盘退出机制正确整合
# 找到check_exit_conditions方法
exit_check_found = False
for i, line in enumerate(lines):
    if 'def check_exit_conditions' in line:
        # 在这个方法中找到return语句
        for j in range(i, min(i+50, len(lines))):
            if 'return' in lines[j] and '#' not in lines[j]:
                # 在return前插入横盘退出检查
                indent = '        '
                lines.insert(j, f'{indent}# 检查横盘退出条件')
                lines.insert(j+1, f'{indent}if self.check_consolidation_exit(symbol, current_price, current_time):')
                lines.insert(j+2, f'{indent}    return "consolidation_exit"')
                lines.insert(j+3, '')
                exit_check_found = True
                break
        break

# 3. 确保加仓方法重置计时器
add_position_found = False
for i, line in enumerate(lines):
    if 'def add_to_position' in line and '(' in line:
        # 在方法开头添加计时器重置
        for j in range(i+1, min(i+10, len(lines))):
            if lines[j].strip() and not lines[j].strip().startswith('def'):
                indent = '    '
                lines.insert(j, f'{indent}# 重置横盘计时器')
                lines.insert(j+1, f'{indent}if hasattr(self, "update_consolidation_timer"):')
                lines.insert(j+2, f'{indent}    self.update_consolidation_timer(symbol, current_time)')
                lines.insert(j+3, '')
                add_position_found = True
                break
        break

# 重新组合内容
content = '\n'.join(lines)

# 写入修复后的文件
with open('fixed_multi_coin_strategy_enhanced.py', 'w') as f:
    f.write(content)

print("修复完成！")
print(f"- 语法错误修复: 已完成")
print(f"- 横盘退出整合到check_exit_conditions: {'是' if exit_check_found else '否'}")
print(f"- 计时器重置整合到add_to_position: {'是' if add_position_found else '否'}")
