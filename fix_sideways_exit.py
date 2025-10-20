#!/usr/bin/env python3
"""
直接修复横盘退出机制
"""

# 读取文件
with open('fixed_multi_coin_strategy_enhanced.py', 'r') as f:
    lines = f.readlines()

# 找到类定义的位置
class_line = -1
for i, line in enumerate(lines):
    if 'class FixedMultiCoinStrategyEnhanced' in line:
        class_line = i
        break

if class_line == -1:
    print("错误: 找不到策略类定义")
    exit(1)

# 在__init__方法中添加横盘退出相关属性
init_found = False
for i in range(class_line, len(lines)):
    if '__init__' in lines[i]:
        # 找到__init__方法的开始
        for j in range(i, len(lines)):
            if 'def ' in lines[j] and j > i:
                # 在__init__方法内部添加属性
                indent = '        '
                new_lines = [
                    f'{indent}self.consolidation_timers = {{}}  # 横盘计时器\n',
                    f'{indent}self.last_add_position_time = {{}}  # 最后加仓时间\n'
                ]
                lines = lines[:j] + new_lines + lines[j:]
                init_found = True
                break
        break

if not init_found:
    print("警告: 找不到__init__方法")

# 添加横盘退出检查方法
# 找到check_exit_conditions方法
exit_method_pos = -1
for i, line in enumerate(lines):
    if 'def check_exit_conditions' in line:
        exit_method_pos = i
        break

if exit_method_pos != -1:
    # 在check_exit_conditions方法后添加横盘退出方法
    indent = '    '
    consolidation_method = [
        '\n',
        f'{indent}def check_consolidation_exit(self, symbol, current_price, current_time):\n',
        f'{indent}    """横盘退出机制: 加仓2次后浮盈横盘1小时退出"""\n',
        f'{indent}    if symbol not in self.positions or not self.positions[symbol]:\n',
        f'{indent}        return False\n',
        f'{indent}    \n',
        f'{indent}    position = self.positions[symbol][0]\n',
        f'{indent}    add_count = getattr(position, "add_count", 0)\n',
        f'{indent}    \n',
        f'{indent}    # 加仓2次后才检查横盘退出\n',
        f'{indent}    if add_count < 2:\n',
        f'{indent}        return False\n',
        f'{indent}    \n',
        f'{indent}    # 检查浮盈状态\n',
        f'{indent}    if current_price <= position.entry_price:\n',
        f'{indent}        return False\n',
        f'{indent}    \n',
        f'{indent}    # 初始化或重置计时器\n',
        f'{indent}    if symbol not in self.consolidation_timers:\n',
        f'{indent}        self.consolidation_timers[symbol] = current_time\n',
        f'{indent}        return False\n',
        f'{indent}    \n',
        f'{indent}    # 检查是否达到1小时\n',
        f'{indent}    time_diff = current_time - self.consolidation_timers[symbol]\n',
        f'{indent}    if time_diff >= 3600:  # 1小时\n',
        f'{indent}        print(f"横盘退出触发: {{symbol}}, 加仓次数: {{add_count}}, 持仓时间: {{time_diff}}秒")\n',
        f'{indent}        return True\n',
        f'{indent}    \n',
        f'{indent}    return False\n',
        '\n',
        f'{indent}def update_consolidation_timer(self, symbol, current_time):\n',
        f'{indent}    """加仓时重置横盘计时器"""\n',
        f'{indent}    self.consolidation_timers[symbol] = current_time\n',
        f'{indent}    print(f"横盘计时器重置: {{symbol}}, 时间: {{current_time}}")\n'
    ]
    
    # 找到check_exit_conditions方法的结束
    method_end = exit_method_pos
    indent_level = 0
    for i in range(exit_method_pos, len(lines)):
        if 'def ' in lines[i] and i > exit_method_pos and indent_level == 0:
            method_end = i
            break
        # 计算缩进级别
        if lines[i].strip():
            current_indent = len(lines[i]) - len(lines[i].lstrip())
            if i == exit_method_pos:
                base_indent = current_indent
            elif current_indent <= base_indent and i > exit_method_pos:
                method_end = i
                break
    
    lines = lines[:method_end] + consolidation_method + lines[method_end:]

# 写入修复后的文件
with open('fixed_multi_coin_strategy_enhanced.py', 'w') as f:
    f.writelines(lines)

print("横盘退出机制已成功添加到策略中！")
