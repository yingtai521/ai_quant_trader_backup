"""
深度配置检查
"""

print("🔍 深度配置检查开始...")

try:
    # 1. 检查基础配置导入
    from config import TRADING_CONFIG, SYMBOL_CONFIG, EXCHANGE_CONFIG, STRATEGY_CONFIG, RISK_CONFIG
    print("✅ 基础配置导入成功")
    
    # 2. 检查TRADING_CONFIG完整性
    print("\n📊 TRADING_CONFIG检查:")
    required_trading = ['symbol', 'INITIAL_POSITION', 'STOP_LOSS_PERCENT', 'DAILY_STOP_LOSS']
    for key in required_trading:
        if key in TRADING_CONFIG:
            print(f"  ✅ {key}: {TRADING_CONFIG[key]}")
        else:
            print(f"  ❌ {key}: 缺失")
    
    # 3. 检查EXCHANGE_CONFIG完整性
    print("\n📊 EXCHANGE_CONFIG检查:")
    required_exchange = ['leverage', 'margin_mode']  # 根据exchange_api.py的需求
    for key in required_exchange:
        if key in EXCHANGE_CONFIG:
            print(f"  ✅ {key}: {EXCHANGE_CONFIG[key]}")
        else:
            print(f"  ❌ {key}: 缺失")
    
    # 4. 检查密钥配置
    print("\n🔐 密钥配置检查:")
    try:
        from config_secret import OKX_CONFIG
        secret_keys = ['api_key', 'secret', 'password']
        for key in secret_keys:
            if key in OKX_CONFIG:
                value = OKX_CONFIG[key]
                if value and value != 'YOUR_API_KEY_HERE':
                    print(f"  ✅ {key}: 已配置")
                else:
                    print(f"  ⚠️  {key}: 需要配置真实密钥")
            else:
                print(f"  ❌ {key}: 缺失")
    except ImportError:
        print("  ❌ config_secret.py 导入失败")
    except Exception as e:
        print(f"  ❌ 密钥配置检查失败: {e}")
        
except SyntaxError as e:
    print(f"❌ 配置文件存在语法错误: {e}")
    import traceback
    traceback.print_exc()
except Exception as e:
    print(f"❌ 配置检查失败: {e}")
    import traceback
    traceback.print_exc()

print("\n🎯 配置检查完成")
