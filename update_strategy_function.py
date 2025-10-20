# 读取配置文件
with open('unified_strategy_config.py', 'r') as f:
    content = f.read()

# 更新 get_strategy_parameters 函数
old_function = '''def get_strategy_parameters():
    """获取所有策略参数"""
    return {
        'initial_capital': INITIAL_CAPITAL,
        'leverage': LEVERAGE,
        'first_position_ratio': FIRST_POSITION_RATIO,
        'add_position_ratio': ADD_POSITION_RATIO,
        'max_loss_per_trade': MAX_LOSS_PER_TRADE,
        'volatility_threshold': VOLATILITY_THRESHOLD,
        'confidence_threshold': CONFIDENCE_THRESHOLD,
        'consolidation_low_vol': CONSOLIDATION_LOW_VOL,
        'consolidation_medium_vol': CONSOLIDATION_MEDIUM_VOL,
        'consolidation_high_vol': CONSOLIDATION_HIGH_VOL
    }'''

new_function = '''def get_strategy_parameters():
    """获取所有策略参数"""
    return {
        'initial_capital': INITIAL_CAPITAL,
        'leverage': LEVERAGE,
        'first_position_ratio': FIRST_POSITION_RATIO,
        'add_position_ratio': ADD_POSITION_RATIO,
        'max_loss_per_trade': MAX_LOSS_PER_TRADE,
        'volatility_threshold': VOLATILITY_THRESHOLD,
        'confidence_threshold': CONFIDENCE_THRESHOLD,
        'consolidation_low_vol': CONSOLIDATION_LOW_VOL,
        'consolidation_medium_vol': CONSOLIDATION_MEDIUM_VOL,
        'consolidation_high_vol': CONSOLIDATION_HIGH_VOL,
        'volatility_threshold_low': VOLATILITY_THRESHOLD_LOW,
        'volatility_threshold_medium': VOLATILITY_THRESHOLD_MEDIUM,
        'add_position_times': ADD_POSITION_TIMES,
        'add_position_intervals': ADD_POSITION_INTERVALS,
        'trailing_stop_1': TRAILING_STOP_1,
        'trailing_stop_2': TRAILING_STOP_2
    }'''

# 替换函数
if old_function in content:
    content = content.replace(old_function, new_function)
    print("✅ 已更新策略参数函数")
else:
    # 如果旧函数不存在，直接添加新函数
    import re
    # 找到原函数并替换
    pattern = r'def get_strategy_parameters\(\):.*?return \{.*?\}'
    if re.search(pattern, content, re.DOTALL):
        content = re.sub(pattern, new_function, content, flags=re.DOTALL)
        print("✅ 已使用正则表达式更新函数")
    else:
        print("❌ 未找到原函数，需要手动添加")

# 保存更新
with open('unified_strategy_config.py', 'w') as f:
    f.write(content)
