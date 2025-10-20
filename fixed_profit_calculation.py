def demonstrate_profit_calculation_error():
    """演示盈亏计算错误和修复方案"""
    
    print("=== 盈亏计算错误演示 ===")
    
    # 模拟交易场景
    initial_entry_price = 50000
    initial_quantity = 0.1
    
    # 第一次加仓
    add1_price = 50100
    add1_quantity = 0.016
    total_quantity = initial_quantity + add1_quantity
    
    # 平仓价格
    exit_price = 50200
    
    print("交易场景:")
    print(f"初始开仓: {initial_quantity} BTC @ ${initial_entry_price}")
    print(f"第一次加仓: {add1_quantity} BTC @ ${add1_price}") 
    print(f"总仓位: {total_quantity} BTC")
    print(f"平仓价格: ${exit_price}")
    
    # ❌ 错误计算（当前代码）
    wrong_profit = (exit_price - initial_entry_price) * total_quantity
    
    # ✅ 正确计算
    correct_profit = (exit_price - initial_entry_price) * initial_quantity + (exit_price - add1_price) * add1_quantity
    
    print(f"\n❌ 错误计算: ${wrong_profit:.2f}")
    print(f"✅ 正确计算: ${correct_profit:.2f}")
    print(f"�� 计算差异: ${wrong_profit - correct_profit:.2f}")
    print(f"📈 错误放大倍数: {wrong_profit / correct_profit:.2f}x")
    
    return wrong_profit, correct_profit

# 运行演示
demonstrate_profit_calculation_error()
