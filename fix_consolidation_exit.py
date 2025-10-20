#!/usr/bin/env python3
"""
修复横盘退出机制
"""

import re

# 读取原文件
with open('fixed_multi_coin_strategy_enhanced.py', 'r') as f:
    content = f.read()

# 检查是否已经有横盘退出机制
if "横盘退出" in content or "consolidation_exit" in content:
    print("横盘退出机制已存在")
else:
    print("正在添加横盘退出机制...")
    
    # 在类中添加横盘退出相关属性
    class_pattern = r"(class FixedMultiCoinStrategyEnhanced.*?:)(\s*\n\s*def __init__)"
    class_replacement = r'\1\n    def __init__(self, *args, **kwargs):\n        super().__init__(*args, **kwargs)\n        self.consolidation_timers = {}  # 横盘计时器\n        self.last_add_position_time = {}  # 最后加仓时间\n\2'
    content = re.sub(class_pattern, class_replacement, content)
    
    # 在退出检查函数中添加横盘退出逻辑
    exit_pattern = r"(def check_exit_conditions.*?return.*?\n)"
    exit_replacement = r'\1\n    def check_consolidation_exit(self, symbol, current_price, current_time):\n        \"\"\"检查横盘退出条件\"\"\"\n        if symbol not in self.positions or not self.positions[symbol]:\n            return False\n            \n        position = self.positions[symbol][0]\n        \n        # 检查加仓次数\n        add_count = getattr(position, \'add_count\', 0)\n        \n        # 加仓2次后才开始检查横盘退出\n        if add_count < 2:\n            return False\n            \n        # 检查浮盈状态\n        if current_price <= position.entry_price:\n            return False\n            \n        # 初始化计时器\n        if symbol not in self.consolidation_timers:\n            self.consolidation_timers[symbol] = current_time\n            return False\n            \n        # 检查是否达到1小时\n        time_diff = current_time - self.consolidation_timers[symbol]\n        if time_diff >= 3600:  # 1小时\n            print(f\"横盘退出触发: {symbol}, 加仓次数: {add_count}, 持仓时间: {time_diff}秒\")\n            return True\n            \n        return False\n    \n    def update_consolidation_timer(self, symbol, current_time):\n        \"\"\"更新横盘计时器（加仓时重置）\"\"\"\n        self.consolidation_timers[symbol] = current_time\n        print(f\"横盘计时器重置: {symbol}, 时间: {current_time}\")'
    
    content = re.sub(exit_pattern, exit_replacement, content)
    
    # 保存修复后的文件
    with open('fixed_multi_coin_strategy_enhanced.py', 'w') as f:
        f.write(content)
    
    print("横盘退出机制添加完成！")

