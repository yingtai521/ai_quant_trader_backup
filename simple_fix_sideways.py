#!/usr/bin/env python3
"""
简单直接地添加横盘退出机制
"""

# 读取原文件
with open('fixed_multi_coin_strategy_enhanced.py', 'r') as f:
    content = f.read()

# 在文件的末尾添加横盘退出机制
sideways_code = """

    # ==================== 横盘退出机制 ====================
    def check_consolidation_exit(self, symbol, current_price, current_time):
        \"\"\"
        横盘退出机制: 
        - 加仓2次后，浮盈状态下横盘1小时退出
        - 触发再次加仓则1小时计时重置
        - 最多加仓5次，之后触发3%追踪止盈
        \"\"\"
        if symbol not in self.positions or not self.positions[symbol]:
            return False
        
        position = self.positions[symbol][0]
        add_count = getattr(position, 'add_count', 0)
        
        # 加仓2次后才检查横盘退出
        if add_count < 2:
            return False
        
        # 检查浮盈状态
        if current_price <= position.entry_price:
            return False
        
        # 初始化计时器
        if symbol not in getattr(self, 'consolidation_timers', {}):
            self.consolidation_timers = getattr(self, 'consolidation_timers', {})
            self.consolidation_timers[symbol] = current_time
            return False
        
        # 检查是否达到1小时
        time_diff = current_time - self.consolidation_timers[symbol]
        if time_diff >= 3600:  # 1小时
            print(f"横盘退出触发: {symbol}, 加仓次数: {add_count}, 持仓时间: {time_diff}秒")
            return True
        
        return False

    def update_consolidation_timer(self, symbol, current_time):
        \"\"\"加仓时重置横盘计时器\"\"\"
        if not hasattr(self, 'consolidation_timers'):
            self.consolidation_timers = {}
        self.consolidation_timers[symbol] = current_time
        print(f"横盘计时器重置: {symbol}, 时间: {current_time}")
"""

# 在类定义的末尾添加横盘退出代码
# 找到类的结束位置（最后一个方法之后）
last_method = max(content.rfind("def "), content.rfind("    def "))
if last_method != -1:
    # 找到最后一个方法的结束
    class_end = content.find("\n\n", last_method)
    if class_end == -1:
        class_end = len(content)
    
    # 在类结束前插入横盘退出代码
    new_content = content[:class_end] + sideways_code + content[class_end:]
    
    with open('fixed_multi_coin_strategy_enhanced.py', 'w') as f:
        f.write(new_content)
    print("横盘退出机制添加成功！")
else:
    print("错误: 找不到类的方法定义")

