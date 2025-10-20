#!/usr/bin/env python3
"""
🚨 紧急修复所有缩进错误
"""

def emergency_fix():
    filename = "fixed_multi_coin_strategy.py"
    
    with open(filename, 'r') as file:
        lines = file.readlines()
    
    # 修复所有缩进问题
    fixed_lines = []
    in_function = False
    function_indent = 0
    
    for line in lines:
        # 检查是否在函数定义中
        if line.strip().startswith('def '):
            in_function = True
            function_indent = len(line) - len(line.lstrip())
            fixed_lines.append(line)
            continue
            
        # 如果在函数内部，确保正确的缩进
        if in_function and line.strip() and not line.strip().startswith('#'):
            current_indent = len(line) - len(line.lstrip())
            # 如果缩进不正确，修复为4个空格
            if current_indent < function_indent + 4 and line.strip():
                fixed_line = ' ' * (function_indent + 4) + line.lstrip()
                fixed_lines.append(fixed_line)
            else:
                fixed_lines.append(line)
        else:
            fixed_lines.append(line)
            
        # 检查函数结束
        if in_function and line.strip() and line.strip().startswith('return ') and len(line) - len(line.lstrip()) <= function_indent:
            in_function = False
    
    # 保存修复
    with open(filename, 'w') as file:
        file.writelines(fixed_lines)
    
    print("✅ 紧急缩进修复完成!")

if __name__ == "__main__":
    emergency_fix()
