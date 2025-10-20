"""
全面配置检查，找出所有缺失的配置项
"""

print("�� 全面配置检查开始...")

# 检查所有可能需要的配置项
required_configs = {
    'TRADING_CONFIG': ['symbol', 'INITIAL_POSITION', 'STOP_LOSS_PERCENT', 'DAILY_STOP_LOSS', 
                      'ADD_POSITION_RATE', 'MAX_ADD_POSITIONS', 'TOTAL_INCREASE_LIMIT'],
    'EXCHANGE_CONFIG': ['SAFE_MODE', 'MAX_RETRIES', 'RETRY_DELAY', 'SANDBOX', 'VERBOSE', 
                       'TIMEOUT', 'leverage', 'margin_mode'],
    'SYMBOL_CONFIG': ['SYMBOL', 'TIMEFRAME', 'LIMIT'],
    'STRATEGY_CONFIG': ['EMA_FAST', 'EMA_SLOW', 'RSI_PERIOD', 'MACD_FAST', 'MACD_SLOW', 'MACD_SIGNAL', 'ATR_PERIOD'],
    'RISK_CONFIG': ['MAX_DRAWDOWN', 'MAX_POSITION_SIZE', 'VOLATILITY_THRESHOLD'],
    'ADD_POSITION_CONFIG': ['add_interval_percent', 'add_profit_ratio', 'max_add_count', 'stop_add_percent'],
    'DYNAMIC_TAKE_PROFIT': ['level1_trigger', 'level1_drawdown', 'level2_trigger', 'level2_drawdown'],
    'SIDEWAYS_EXIT_CONFIG': ['level1_max_positions', 'level1_timeframe_hours', 'level1_target_positions',
                            'level2_max_positions', 'level2_timeframe_hours', 'level2_target_profit'],
    'TAKE_PROFIT_CONFIG': ['level1_trigger', 'level1_drawdown', 'level2_trigger', 'level2_drawdown']
}

try:
    from config import *
    print("✅ 基础配置导入成功")
    
    missing_configs = []
    
    for config_name, required_keys in required_configs.items():
        if config_name not in globals():
            missing_configs.append(f"❌ 缺失整个配置项: {config_name}")
            continue
            
        config_obj = globals()[config_name]
        for key in required_keys:
            if key not in config_obj:
                missing_configs.append(f"❌ {config_name} 缺失: {key}")
    
    if missing_configs:
        print("\n⚠️ 发现缺失的配置项:")
        for item in missing_configs:
            print(f"  {item}")
    else:
        print("🎉 所有配置项完整!")
        
except Exception as e:
    print(f"❌ 配置检查失败: {e}")
    import traceback
    traceback.print_exc()

print("\n🔧 尝试修复缺失配置...")

# 自动修复缺失配置
config_content = """
# 横盘退出配置
SIDEWAYS_EXIT_CONFIG = {
    'level1_max_positions': 5,
    'level1_timeframe_hours': 1,
    'level1_target_positions': 6,
    'level2_max_positions': 10,
    'level2_timeframe_hours': 1,
    'level2_target_profit': 0.03
}

# 动态止盈配置
TAKE_PROFIT_CONFIG = {
    'level1_trigger': 3.0,
    'level1_drawdown': 20.0,
    'level2_trigger': 7.0,
    'level2_drawdown': 25.0
}
"""

# 检查并添加缺失配置
try:
    with open('config.py', 'a') as f:
        if 'SIDEWAYS_EXIT_CONFIG' not in open('config.py').read():
            f.write('\n# 横盘退出配置\nSIDEWAYS_EXIT_CONFIG = {\n    ' + 
                   "'level1_max_positions': 5,\n    'level1_timeframe_hours': 1,\n    " +
                   "'level1_target_positions': 6,\n    'level2_max_positions': 10,\n    " +
                   "'level2_timeframe_hours': 1,\n    'level2_target_profit': 0.03\n}\n")
            print("✅ 已添加 SIDEWAYS_EXIT_CONFIG")
        
        if 'TAKE_PROFIT_CONFIG' not in open('config.py').read():
            f.write('\n# 动态止盈配置\nTAKE_PROFIT_CONFIG = {\n    ' +
                   "'level1_trigger': 3.0,\n    'level1_drawdown': 20.0,\n    " +
                   "'level2_trigger': 7.0,\n    'level2_drawdown': 25.0\n}\n")
            print("✅ 已添加 TAKE_PROFIT_CONFIG")
            
except Exception as e:
    print(f"❌ 自动修复失败: {e}")

print("🔍 配置检查完成")
