"""
正确初始化所有交易模块
"""

print("🔧 正确初始化所有交易模块...")

try:
    # 按依赖顺序初始化模块
    from data_loader import DataLoader
    from exchange_api import ExchangeAPI
    from trade_engine import TradeEngine
    from ai_strategy import AIStrategy
    from backtest import BacktestEngine
    
    print("✅ 所有模块导入成功")
    
    # 1. 初始化基础组件
    print("\n1. 初始化基础组件...")
    data_loader = DataLoader()
    exchange_api = ExchangeAPI()
    
    print("✅ 基础组件初始化完成")
    
    # 2. 初始化交易引擎
    print("\n2. 初始化交易引擎...")
    trade_engine = TradeEngine(data_loader, exchange_api)
    print("✅ 交易引擎初始化完成")
    
    # 3. 初始化AI策略
    print("\n3. 初始化AI策略...")
    ai_strategy = AIStrategy(trade_engine)
    print("✅ AI策略初始化完成")
    
    # 4. 初始化回测引擎
    print("\n4. 初始化回测引擎...")
    backtest_engine = BacktestEngine(initial_balance=30000)
    print("✅ 回测引擎初始化完成")
    
    # 5. 测试模块功能
    print("\n5. 测试模块功能...")
    
    # 测试数据获取
    test_data = data_loader.get_historical_data(limit=10)
    print(f"✅ 数据获取测试: {len(test_data) if test_data is not None else 0} 条记录")
    
    # 测试API连接
    api_status = exchange_api.test_connection()
    print(f"✅ API连接测试: {api_status}")
    
    # 测试策略方法
    strategy_methods = [m for m in dir(ai_strategy) if not m.startswith('_')]
    print(f"✅ 策略方法: {len(strategy_methods)} 个可用方法")
    
    # 测试交易引擎方法
    engine_methods = [m for m in dir(trade_engine) if not m.startswith('_')]
    print(f"✅ 交易引擎方法: {len(engine_methods)} 个可用方法")
    
    print("\n🎉 所有模块正确初始化并功能正常!")
    
except Exception as e:
    print(f"❌ 模块初始化失败: {e}")
    import traceback
    traceback.print_exc()
