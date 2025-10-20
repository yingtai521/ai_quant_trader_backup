#!/usr/bin/env python3
import re

with open('fixed_multi_coin_strategy_enhanced.py', 'r') as f:
    content = f.read()

# 找到check_exit_conditions方法并在其中添加横盘退出检查
if "def check_exit_conditions" in content:
    # 在return语句前添加横盘退出检查
    if "return 'trailing_stop'" in content:
        content = content.replace(
            "        return 'trailing_stop'",
            "        # 检查横盘退出条件\n        if self.check_consolidation_exit(symbol, current_price, current_time):\n            return 'consolidation_exit'\n        \n        return 'trailing_stop'"
        )

# 在加仓方法中重置横盘计时器
if "def add_to_position" in content:
    # 在方法开头添加计时器重置
    if "def add_to_position(self, symbol, current_price, current_time):" in content:
        content = content.replace(
            "    def add_to_position(self, symbol, current_price, current_time):",
            "    def add_to_position(self, symbol, current_price, current_time):\n        # 重置横盘计时器\n        if hasattr(self, 'update_consolidation_timer'):\n            self.update_consolidation_timer(symbol, current_time)"
        )

# 保存修改
with open('fixed_multi_coin_strategy_enhanced.py', 'w') as f:
    f.write(content)

print("横盘退出机制已整合到策略逻辑中")
