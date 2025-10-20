#!/usr/bin/env python3
"""
修复策略类名
"""

with open('fixed_multi_coin_strategy_enhanced.py', 'r') as f:
    content = f.read()

# 将 SmartMultiCoinStrategy 改为 FixedMultiCoinStrategyEnhanced
content = content.replace('class SmartMultiCoinStrategy', 'class FixedMultiCoinStrategyEnhanced')

with open('fixed_multi_coin_strategy_enhanced.py', 'w') as f:
    f.write(content)

print("策略类名已修复为 FixedMultiCoinStrategyEnhanced")
