"""
配置系统完整性验证
"""

try:
    from config import TRADING_CONFIG, SYMBOL_CONFIG, EXCHANGE_CONFIG, STRATEGY_CONFIG, RISK_CONFIG
    from config_secret import API_KEY, API_SECRET, API_PASSPHRASE
    
    print("✅ 基础配置导入成功")
    
    # 检查必要配置项
    required_trading = ['symbol', 'INITIAL_POSITION', 'STOP_LOSS_PERCENT']
    required_symbol = ['SYMBOL', 'TIMEFRAME']
    required_secret = ['API_KEY', 'API_SECRET']
    
    missing = []
    
    for key in required_trading:
        if key not in TRADING_CONFIG:
            missing.append(f"TRADING_CONFIG['{key}']")
    
    for key in required_symbol:
        if key not in SYMBOL_CONFIG:
            missing.append(f"SYMBOL_CONFIG['{key}']")
    
    # 检查密钥配置（不显示具体值）
    secret_vars = ['API_KEY', 'API_SECRET', 'API_PASSPHRASE']
    for var in secret_vars:
        try:
            value = globals()[var]
            if not value or value == 'YOUR_API_KEY_HERE':
                missing.append(f"config_secret.{var} (未配置)")
        except:
            missing.append(f"config_secret.{var} (缺失)")
    
    if missing:
        print("❌ 缺失的配置项:")
        for item in missing:
            print(f"   - {item}")
    else:
        print("✅ 所有必要配置项完整")
        
except Exception as e:
    print(f"❌ 配置验证失败: {e}")
    import traceback
    traceback.print_exc()
