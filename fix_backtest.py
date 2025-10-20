# 读取文件内容
with open('accurate_backtest.py', 'r') as f:
    content = f.read()

# 修复 max_loss_amount 未定义的问题
old_code = '''    def check_stop_loss(self, position, current_price):
        \"\"\"检查止损条件\"\"\"
        current_profit = (current_price - position['entry_price']) * position['quantity']
        if current_profit <= -max_loss_amount:  # $100 止损
            return True
        return False'''

new_code = '''    def check_stop_loss(self, position, current_price):
        \"\"\"检查止损条件\"\"\"
        from unified_strategy_config import MAX_LOSS_PER_TRADE, INITIAL_CAPITAL
        max_loss_amount = INITIAL_CAPITAL * MAX_LOSS_PER_TRADE
        current_profit = (current_price - position['entry_price']) * position['quantity']
        if current_profit <= -max_loss_amount:
            return True
        return False'''

# 替换代码
content = content.replace(old_code, new_code)

# 保存修复后的文件
with open('accurate_backtest.py', 'w') as f:
    f.write(content)

print("✅ 已修复止损检查逻辑")
