def precise_diagnosis():
    print("=== 精确计算验证 ===")
    initial_balance = 10000
    first_position_ratio = 0.005
    leverage = 100
    price = 50000
    
    first_margin = initial_balance * first_position_ratio
    position_value = first_margin * leverage
    quantity = position_value / price
    
    print(f"首单保证金: {first_margin} USDT")
    print(f"首单仓位价值: {position_value} USDT")
    print(f"合约数量: {quantity} BTC")
    
    price_change = 0.002
    new_price = price * (1 + price_change)
    
    correct_pnl = (new_price - price) * quantity
    print(f"\n价格变动 {price_change*100}% 的正确盈亏: {correct_pnl:.2f} USDT")
    
    wrong_pnl_1 = position_value * price_change
    wrong_pnl_2 = correct_pnl * leverage
    wrong_pnl_3 = initial_balance * price_change
    
    print(f"错误计算1: {wrong_pnl_1:.2f} USDT")
    print(f"错误计算2: {wrong_pnl_2:.2f} USDT")
    print(f"错误计算3: {wrong_pnl_3:.2f} USDT")
    
    correct_roi = (correct_pnl / initial_balance) * 100
    wrong_roi_1 = (wrong_pnl_1 / initial_balance) * 100
    wrong_roi_2 = (correct_pnl / first_margin) * 100
    
    print(f"\n收益率验证:")
    print(f"正确收益率: {correct_roi:.6f}%")
    print(f"错误收益率1: {wrong_roi_1:.6f}%")
    print(f"错误收益率2: {wrong_roi_2:.6f}%")
    
    print(f"\n=== 问题分析 ===")
    print(f"错误计算2 放大了 {wrong_pnl_2/correct_pnl:.0f} 倍")
    print(f"错误收益率2 放大了 {wrong_roi_2/correct_roi:.0f} 倍")

precise_diagnosis()
