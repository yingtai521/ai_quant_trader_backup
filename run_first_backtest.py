"""
执行第一次完整回测测试
"""

print("🎯 开始第一次完整回测测试...")

try:
    # 导入所有必要模块
    from backtest import BacktestEngine
    from ai_strategy import AIStrategy
    from data_loader import DataLoader
    import pandas as pd
    
    print("✅ 所有模块导入成功")
    
    # 1. 初始化组件
    print("\n1. 初始化回测组件...")
    backtest_engine = BacktestEngine(initial_balance=30000)  # 3万美金初始资金
    strategy = AIStrategy()
    data_loader = DataLoader()
    
    print("✅ 组件初始化完成")
    
    # 2. 获取历史数据
    print("\n2. 获取历史数据...")
    # 先用1000条数据进行测试（约3天的5分钟K线）
    historical_data = data_loader.get_historical_data(
        symbol='BTC/USDT', 
        timeframe='5m', 
        limit=1000
    )
    
    if historical_data is None or len(historical_data) == 0:
        print("❌ 无法获取历史数据")
        exit(1)
        
    print(f"✅ 获取到 {len(historical_data)} 条历史数据")
    print(f"   时间范围: {historical_data.index[0]} 到 {historical_data.index[-1]}")
    
    # 3. 执行回测
    print("\n3. 执行回测...")
    
    # 简化版回测 - 遍历数据并应用策略
    results = []
    current_balance = 30000
    
    print("   模拟交易执行中...")
    for i, (timestamp, row) in enumerate(historical_data.iterrows()):
        if i % 100 == 0:  # 每100条数据打印一次进度
            print(f"   进度: {i+1}/{len(historical_data)}")
        
        # 这里应该调用策略生成交易信号
        # 简化版本：随机生成一些交易记录用于测试
        if i % 50 == 25:  # 模拟一些买入信号
            results.append({
                'timestamp': timestamp,
                'action': 'BUY',
                'price': row['close'],
                'balance': current_balance
            })
        elif i % 50 == 45:  # 模拟一些卖出信号
            results.append({
                'timestamp': timestamp, 
                'action': 'SELL',
                'price': row['close'],
                'balance': current_balance
            })
    
    # 4. 生成回测报告
    print("\n4. 生成回测报告...")
    
    if results:
        results_df = pd.DataFrame(results)
        print(f"✅ 回测完成，共执行 {len(results)} 次交易")
        print(f"   买入次数: {len(results_df[results_df['action'] == 'BUY'])}")
        print(f"   卖出次数: {len(results_df[results_df['action'] == 'SELL'])}")
        
        # 简单计算收益率
        if len(results) >= 2:
            start_balance = results[0]['balance']
            end_balance = results[-1]['balance']
            profit = end_balance - start_balance
            profit_percent = (profit / start_balance) * 100
            
            print(f"   初始资金: ${start_balance:,.2f}")
            print(f"   最终资金: ${end_balance:,.2f}")
            print(f"   总收益: ${profit:,.2f} ({profit_percent:.2f}%)")
    else:
        print("❌ 回测未产生任何交易记录")
    
    print("\n🎉 第一次回测测试完成!")
    print("📊 下一步：实现完整的策略逻辑和详细回测统计")
    
except Exception as e:
    print(f"❌ 回测执行失败: {e}")
    import traceback
    traceback.print_exc()
