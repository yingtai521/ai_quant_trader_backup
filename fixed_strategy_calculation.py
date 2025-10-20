def fixed_calculation_test():
    """修复盈亏计算问题的测试"""
    
    print("=== 修复盈亏计算测试 ===")
    
    # 严格按参数计算
    initial_balance = 10000
    first_position_ratio = 0.005  # 0.5%
    leverage = 100
    price = 50000
    
    # 1. 首单计算
    first_margin = initial_balance * first_position_ratio  # 50 USDT
    position_value = first_margin * leverage  # 5,000 USDT
    quantity = position_value / price  # 0.1 BTC
    
    print(f"首单保证金: {first_margin} USDT")
    print(f"首单仓位价值: {position_value} USDT")
    print(f"合约数量: {quantity} BTC")
    
    # 2. 模拟一次交易
    entry_price = 50000
    exit_price = 50100  # 上涨0.2%
    
    # 正确盈亏计算
    correct_pnl = (exit_price - entry_price) * quantity
    print(f"\n价格从 {entry_price} 到 {exit_price} 的正确盈亏: {correct_pnl:.2f} USDT")
    
    # 3. 检查实际策略中的计算
    print(f"\n=== 检查策略实现 ===")
    
    # 模拟策略中的计算
    current_value = quantity * exit_price  # 仓位当前价值
    entry_value = quantity * entry_price   # 仓位入场价值  
    current_profit_value = current_value - entry_value
    
    print(f"入场价值: {entry_value:.2f} USDT")
    print(f"当前价值: {current_value:.2f} USDT") 
    print(f"盈亏金额: {current_profit_value:.2f} USDT")
    
    # 4. 验证加仓计算
    add_margin = current_profit_value * 0.8  # 盈利的80%作为新保证金
    add_quantity = (add_margin * leverage) / exit_price
    add_position_value = add_quantity * exit_price
    
    print(f"\n加仓计算:")
    print(f"加仓保证金: {add_margin:.2f} USDT")
    print(f"加仓数量: {add_quantity:.6f} BTC")
    print(f"加仓仓位价值: {add_position_value:.2f} USDT")
    
    return correct_pnl

# 运行修复测试
fixed_calculation_test()
