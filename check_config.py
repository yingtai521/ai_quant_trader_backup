# 检查config.py结构
try:
    import config
    print("✅ config.py 导入成功")
    print("📋 config.py 内容:")
    for item in dir(config):
        if not item.startswith("__"):
            print(f"   {item}: {getattr(config, item)}")
except Exception as e:
    print(f"❌ config.py 导入失败: {e}")
    print("🔧 创建基础config...")
    
    # 创建基础配置
    config_content = '''
# 交易配置
TRADE_CONFIG = {
    'initial_capital': 30000,
    'max_position_size': 5000,
    'stop_loss_pct': 0.02,
    'take_profit_pct': 0.03,
    'max_open_positions': 5
}

# 策略配置
STRATEGY_CONFIG = {
    'rsi_period': 14,
    'macd_fast': 12,
    'macd_slow': 26,
    'macd_signal': 9,
    'bb_period': 20
}

# 风险配置
RISK_CONFIG = {
    'max_daily_loss': 0.05,
    'max_drawdown': 0.15,
    'volatility_threshold': 0.02
}
'''
    with open('config_fixed.py', 'w') as f:
        f.write(config_content)
    print("✅ 已创建 config_fixed.py")
