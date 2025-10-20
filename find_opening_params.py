#!/usr/bin/env python3
"""
查找策略文件中的开仓参数
"""

import re

def find_parameters_in_file(filename):
    print(f"🔍 在 {filename} 中查找开仓参数...")
    
    with open(filename, 'r') as f:
        content = f.read()
    
    # 查找波动率相关参数
    volatility_patterns = [
        r'volatility.*threshold.*=.*(\d+\.?\d*)',
        r'volatility_threshold.*=.*(\d+\.?\d*)',
        r'self\.volatility.*=.*(\d+\.?\d*)'
    ]
    
    # 查找布林带宽度参数
    bb_patterns = [
        r'bb_width.*threshold.*=.*(\d+\.?\d*)',
        r'bollinger.*width.*=.*(\d+\.?\d*)',
        r'self\.bb_width.*=.*(\d+\.?\d*)'
    ]
    
    # 查找置信度参数
    confidence_patterns = [
        r'confidence.*threshold.*=.*(\d+\.?\d*)',
        r'min_confidence.*=.*(\d+\.?\d*)',
        r'self\.confidence.*=.*(\d+\.?\d*)'
    ]
    
    print("\n📊 当前参数值:")
    for pattern in volatility_patterns:
        matches = re.findall(pattern, content, re.IGNORECASE)
        if matches:
            print(f"  波动率阈值: {matches[0]}")
    
    for pattern in bb_patterns:
        matches = re.findall(pattern, content, re.IGNORECASE)
        if matches:
            print(f"  布林带宽度: {matches[0]}")
    
    for pattern in confidence_patterns:
        matches = re.findall(pattern, content, re.IGNORECASE)
        if matches:
            print(f"  置信度: {matches[0]}")

if __name__ == "__main__":
    find_parameters_in_file("fixed_multi_coin_strategy.py")
