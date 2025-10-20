#!/usr/bin/env python3
"""
🎯 彻底修复多头条件问题
确保多头信号能够正常产生
"""

import re

def comprehensive_buy_fix():
    filename = "fixed_multi_coin_strategy.py"
    
    with open(filename, 'r') as file:
        content = file.read()
    
    print("🔧 执行彻底多头修复...")
    
    # 修复1: 放宽第一个多头条件
    old_buy_condition_1 = r'if current_position < 0\.4 and volatility > 0\.02:'
    new_buy_condition_1 = 'if current_position < 0.5 and volatility > 0.005:'
    content = re.sub(old_buy_condition_1, new_buy_condition_1, content)
    
    # 修复2: 放宽第二个多头条件  
    old_buy_condition_2 = r'elif current_position < 0\.3 and prices\[-1\] > bb\[\'sma\'\] and volatility > 0\.01:'
    new_buy_condition_2 = 'elif current_position < 0.4 and prices[-1] > bb[\'sma\'] and volatility > 0.005:'
    content = re.sub(old_buy_condition_2, new_buy_condition_2, content)
    
    # 修复3: 增加第三个多头条件（价格突破布林带下轨）
    # 在第二个条件后添加新条件
    add_new_condition = """
    # 🎯 新增多头条件：价格突破布林带下轨
    elif current_position < -0.1 and volatility > 0.003:
        confidence = 0.7
        reason = f"价格突破布林带下轨(位置:{current_position:.2f})，波动率{volatility:.2f}%"
        signal = 'buy'
    """
    
    # 在第二个条件后插入新条件
    if 'elif current_position < 0.4 and prices[-1] > bb[\'sma\']' in content:
        insert_point = content.find('elif current_position < 0.4 and prices[-1] > bb[\'sma\']')
        # 找到这个条件的结束位置
        condition_end = content.find('\\n    ', content.find('signal = ', insert_point)) 
        content = content[:condition_end] + add_new_condition + content[condition_end:]
    
    # 保存修改
    with open(filename, 'w') as file:
        file.write(content)
    
    print("✅ 彻底多头修复完成!")
    print("   条件1: 位置<0.5 & 波动率>0.005%")
    print("   条件2: 位置<0.4 & 价格>SMA & 波动率>0.005%") 
    print("   新增条件3: 位置<-0.1 & 波动率>0.003%")
    print("   预计BUY信号将大幅增加")

if __name__ == "__main__":
    comprehensive_buy_fix()
