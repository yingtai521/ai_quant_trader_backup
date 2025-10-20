#!/usr/bin/env python3
"""
将横盘退出机制整合到主退出逻辑中
"""

with open('fixed_multi_coin_strategy_enhanced.py', 'r') as f:
    content = f.read()

# 找到check_exit_conditions方法并在其中添加横盘退出检查
if "def check_exit_conditions" in content:
    # 在check_exit_conditions方法中添加横盘退出检查
    old_pattern = r"(def check_exit_conditions\(.*?\):.*?\n)(.*?)(return.*)"
    
    def replacement(match):
        method_def = match.group(1)
        method_body = match.group(2)
        return_statement = match.group(3)
        
        # 在return语句前添加横盘退出检查
        new_body = method_body + "\n        # 检查横盘退出条件\n        if self.check_consolidation_exit(symbol, current_price, current_time):\n            return 'consolidation_exit'\n        \n        "
        
        return method_def + new_body + return_statement
    
    content = re.sub(old_pattern, replacement, content, flags=re.DOTALL)

# 在加仓方法中重置横盘计时器
if "def add_to_position" in content:
    # 在add_to_position方法中添加计时器重置
    old_add_pattern = r"(def add_to_position\(.*?\):.*?\n)(.*?)(# 更新持仓信息.*?\n)"
    
    def add_replacement(match):
        method_def = match.group(1)
        method_body = match.group(2)
        update_position = match.group(3)
        
        # 在更新持仓信息前添加计时器重置
        new_body = method_body + "\n        # 重置横盘计时器\n        if hasattr(self, 'update_consolidation_timer'):\n            self.update_consolidation_timer(symbol, current_time)\n        \n        " + update_position
        
        return method_def + new_body
    
    content = re.sub(old_add_pattern, add_replacement, content, flags=re.DOTALL)

# 保存修改
with open('fixed_multi_coin_strategy_enhanced.py', 'w') as f:
    f.write(content)

print("横盘退出机制已整合到策略逻辑中")
