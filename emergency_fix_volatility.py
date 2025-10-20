#!/usr/bin/env python3
"""
🚨 紧急修复：窄幅震荡过滤问题
将波动率阈值从0.02%降低到0.005%
"""

import re

def emergency_fix():
    filename = "fixed_multi_coin_strategy.py"
    
    with open(filename, 'r') as file:
        content = file.read()
    
    # 修复1: 窄幅震荡过滤阈值
    old_volatility_threshold = "volatility_threshold = 0.02"
    new_volatility_threshold = "volatility_threshold = 0.005"
    content = re.sub(old_volatility_threshold, new_volatility_threshold, content)
    
    # 修复2: 信号生成条件的波动率要求
    old_signal_vol_1 = "signal_volatility_requirement_1 = 0.01"
    new_signal_vol_1 = "signal_volatility_requirement_1 = 0.005"
    content = re.sub(old_signal_vol_1, new_signal_vol_1, content)
    
    old_signal_vol_2 = "signal_volatility_requirement_2 = 0.015" 
    new_signal_vol_2 = "signal_volatility_requirement_2 = 0.008"
    content = re.sub(old_signal_vol_2, new_signal_vol_2, content)
    
    # 保存修复
    with open(filename, 'w') as file:
        file.write(content)
    
    print("🚨 紧急修复完成!")
    print("✅ 窄幅震荡过滤阈值: 0.02% → 0.005%")
    print("✅ 信号波动率要求1: 0.01% → 0.005%") 
    print("✅ 信号波动率要求2: 0.015% → 0.008%")
    print("")
    print("📊 预期效果:")
    print("   将允许在0.005%-0.02%波动率范围内产生交易")
    print("   预计交易次数将大幅增加")

if __name__ == "__main__":
    emergency_fix()
