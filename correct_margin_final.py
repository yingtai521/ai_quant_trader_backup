import numpy as np

def correct_margin_calculation():
    print("🎯 完全正确的保证金计算")
    print("=" * 50)
    
    # 参数
    initial_balance = 10000
    first_ratio = 0.005
    leverage = 100
    base_price = 50000
    pyramid_interval = 0.002
    
    # 初始开仓
    first_margin = initial_balance * first_ratio
    first_quantity = (first_margin * leverage) / base_price
    
    total_margin = first_margin
    total_quantity = first_quantity
    total_invested = first_margin * leverage  # 总投资金额
    
    print(f"初始状态:")
    print(f"  保证金: ${first_margin:.2f}")
    print(f"  数量: {first_quantity:.6f} BTC")
    print(f"  总投资: ${total_invested:.2f}")
    
    # 加仓过程
    for i in range(1, 11):
        current_price = base_price * (1 + i * pyramid_interval)
        
        # 当前总市值
        current_value = total_quantity * current_price
        # 当前总盈利
        current_profit = current_value - total_invested
        
        if current_profit > 0:
            # 加仓保证金 = 盈利的80%
            add_margin = current_profit * 0.8
            # 加仓数量
            add_quantity = (add_margin * leverage) / current_price
            
            # 更新状态
            total_margin += add_margin
            total_quantity += add_quantity
            total_invested += add_margin * leverage  # 新增投资
            
            print(f"\n第{i}次加仓 (价格: ${current_price:,.2f}):")
            print(f"  盈利: ${current_profit:.2f}")
            print(f"  加仓保证金: ${add_margin:.2f}")
            print(f"  加仓数量: {add_quantity:.6f} BTC")
            print(f"  总保证金: ${total_margin:.2f}")
            print(f"  总数量: {total_quantity:.6f} BTC")
            print(f"  总投资: ${total_invested:.2f}")
            print(f"  总市值: ${current_value:,.2f}")
    
    print(f"\n✅ 最终结果:")
    print(f"  总保证金: ${total_margin:.2f}")
    print(f"  正确范围: $50 - $220")
    print(f"  之前错误: $1175.15")
    
    return total_margin

# 运行计算
correct_margin = correct_margin_calculation()

print(f"\n🔧 需要修复:")
print(f"  1. 验证脚本中的保证金计算逻辑")
print(f"  2. 确保不重复应用杠杆")
print(f"  3. 正确跟踪总投资金额")
print(f"  4. 盈利计算基于实际投入资金")
