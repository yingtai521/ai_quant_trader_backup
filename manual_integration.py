#!/usr/bin/env python3
"""
手动整合横盘退出机制到策略中
"""

# 读取文件
with open('fixed_multi_coin_strategy_enhanced.py', 'r') as f:
    content = f.read()

# 1. 在check_exit_conditions方法中添加横盘退出检查
if 'def check_exit_conditions' in content and 'check_consolidation_exit' not in content:
    # 找到check_exit_conditions方法的return语句
    import re
    pattern = r'(def check_exit_conditions.*?)(return.*?)(\n\S|\Z)'
    
    def add_consolidation_check(match):
        method_body = match.group(1)
        return_statement = match.group(2)
        rest = match.group(3)
        
        # 在return语句前添加横盘退出检查
        consolidation_check = '''
        # 检查横盘退出条件
        if self.check_consolidation_exit(symbol, current_price, current_time):
            return 'consolidation_exit'
        '''
        
        return method_body + consolidation_check + '\n        ' + return_statement + rest
    
    content = re.sub(pattern, add_consolidation_check, content, flags=re.DOTALL)

# 2. 在add_to_position方法中添加计时器重置
if 'def add_to_position' in content and 'update_consolidation_timer' not in content:
    # 找到add_to_position方法的开始
    pattern = r'(def add_to_position.*?:\n)(.*?)(\n    [a-zA-Z]|\n\n)'
    
    def add_timer_reset(match):
        method_def = match.group(1)
        method_start = match.group(2)
        rest = match.group(3)
        
        # 在方法开头添加计时器重置
        timer_reset = '''
        # 重置横盘计时器
        if hasattr(self, 'update_consolidation_timer'):
            self.update_consolidation_timer(symbol, current_time)
        '''
        
        return method_def + method_start + timer_reset + rest
    
    content = re.sub(pattern, add_timer_reset, content, flags=re.DOTALL)

# 写入文件
with open('fixed_multi_coin_strategy_enhanced.py', 'w') as f:
    f.write(content)

print("横盘退出机制已手动整合到策略中")
