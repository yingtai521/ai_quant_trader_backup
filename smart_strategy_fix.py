#!/usr/bin/env python3
"""
🎯 智能策略修复
根据当前市场状况动态调整策略
"""

import re

def smart_fix():
    filename = "fixed_multi_coin_strategy.py"
    
    with open(filename, 'r') as file:
        content = file.read()
    
    print("🎯 执行智能策略修复...")
    
    # 完全重写多头条件，适应当前市场
    new_buy_conditions = '''
    # 🎯 智能多头条件 - 适应当前市场
    # 条件1: 相对低位 + 波动率
    if current_position < 0.6 and volatility > 0.005 and current_position < 0.8:
        confidence = 0.65 + min(volatility * 0.1, 0.2)
        reason = f"相对低位(位置:{current_position:.2f})，波动率{volatility:.2f}%"
        signal = 'buy'
    
    # 条件2: 价格回调到均线附近 + 波动率  
    elif current_position < 0.7 and abs(current_position - 0.5) < 0.2 and volatility > 0.003:
        confidence = 0.7
        reason = f"价格回调至均线附近(位置:{current_position:.2f})，波动率{volatility:.2f}%"
        signal = 'buy'
        
    # 条件3: 强势突破后的回调
    elif current_position > 0.5 and current_position < 0.9 and volatility > 0.01:
        # 检查是否是回调（价格从更高位置回落）
        if len(prices) >= 3 and prices[-1] < max(prices[-3:]):
            confidence = 0.68
            reason = f"强势突破后回调(位置:{current_position:.2f})，波动率{volatility:.2f}%"
            signal = 'buy'
    '''
    
    # 删除旧的多头条件，插入新的智能条件
    # 找到generate_trading_signal函数中的条件部分
    start_marker = "def generate_trading_signal"
    end_marker = "return signal, confidence, reason"
    
    start_index = content.find(start_marker)
    if start_index != -1:
        # 找到函数体开始
        func_start = content.find('):', start_index) + 2
        # 找到return语句
        return_index = content.find(end_marker, func_start)
        
        if return_index != -1:
            # 提取函数开头部分（到第一个条件之前）
            func_opening = content[func_start:content.find('if current_position', func_start)]
            # 提取return语句
            return_stmt = content[return_index:content.find('\\n', return_index) + 1]
            
            # 重建函数
            new_function = f"""{start_marker}{content[start_index+len(start_marker):func_start]}
{func_opening}
{new_buy_conditions}
    
    # 空头条件保持不变
    if current_position > 0.7 and volatility > 0.005:
        confidence = 0.65 + min(volatility * 0.1, 0.2)
        reason = f"布林带上轨附近(位置:{{current_position:.2f}})，波动率{{volatility:.2f}}%"
        signal = 'sell'
        
    elif current_position > 0.8 and prices[-1] < bb['sma'] and volatility > 0.008:
        confidence = 0.7
        reason = f"价格跌破布林带上轨(位置:{{current_position:.2f}})，波动率{{volatility:.2f}}%"
        signal = 'sell'
            
{return_stmt}"""
            
            # 替换整个函数
            content = content[:start_index] + new_function + content[return_index + len(return_stmt):]
    
    # 保存修改
    with open(filename, 'w') as file:
        file.write(content)
    
    print("✅ 智能策略修复完成!")
    print("   新的多头条件适应当前市场状况")
    print("   条件1: 相对低位(位置<0.6) + 波动率")
    print("   条件2: 价格回调至均线附近 + 波动率") 
    print("   条件3: 强势突破后回调")
    print("   预计将产生更多BUY信号")

if __name__ == "__main__":
    smart_fix()
