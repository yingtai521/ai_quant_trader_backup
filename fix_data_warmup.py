#!/usr/bin/env python3
"""
🔥 修复数据预热问题
确保策略开始时有足够的历史数据
"""

import re

def fix_data_warmup():
    filename = "fixed_multi_coin_strategy.py"
    
    with open(filename, 'r') as file:
        content = file.read()
    
    # 查找并修改数据收集部分
    # 增加数据预热期的说明
    
    # 在策略开始时添加数据预热检查
    warmup_check = """
        # 🔥 数据预热检查 - 确保有足够历史数据
        if len(price_history) < 15:  # 至少需要15个数据点
            print(f"   🔄 数据预热中... ({len(price_history)}/15)")
            return 'hold', 0.5, "数据预热中"
    """
    
    # 在generate_trading_signal函数开始处插入预热检查
    if 'def generate_trading_signal' in content:
        # 找到函数开始位置
        func_start = content.find('def generate_trading_signal')
        # 找到函数体的开始（第一个缩进行）
        func_body_start = content.find('\\n    ', func_start) + 1
        # 插入预热检查
        content = content[:func_body_start] + warmup_check + content[func_body_start:]
    
    # 保存修改
    with open(filename, 'w') as file:
        file.write(content)
    
    print("✅ 数据预热修复完成!")
    print("   添加了数据预热检查，确保有足够历史数据后再生成信号")

if __name__ == "__main__":
    fix_data_warmup()
