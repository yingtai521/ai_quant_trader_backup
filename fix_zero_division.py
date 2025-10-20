#!/usr/bin/env python3
"""
修复回测中的除零错误
"""

with open('multi_timeframe_backtest.py', 'r') as f:
    content = f.read()

# 修复除零错误
old_code = 'symbol_wins/symbol_trades*100'
new_code = '(symbol_wins/symbol_trades*100 if symbol_trades > 0 else 0)'
content = content.replace(old_code, new_code)

with open('multi_timeframe_backtest.py', 'w') as f:
    f.write(content)

print("除零错误已修复")
