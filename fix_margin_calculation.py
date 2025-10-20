import numpy as np

def calculate_correct_margin():
    print("🔍 正确保证金计算验证")
    print("=" * 50)
    
    # 参数设置
    initial_balance = 10000
    first_position_ratio = 0.005  # 0.5%
    leverage = 100
    pyramid_interval = 0.002  # 0.2%
    base_price = 50000
    
    # 初始开仓
    first_margin = initial_balance * first_position_ratio  # 50 USDT
    first_quantity = (first_margin * leverage) / base_price  # 0.1 BTC
    
    print(f"初始保证金: ${first_margin:.2f}")
    print(f"初始仓位: {first_quantity:.4f} BTC")
    print(f"初始仓位价值: ${first_quantity * base_price:,.2f}")
    
    # 模拟加仓过程
    total_margin = first_margin
    total_quantity = first_quantity
    current_price = base_price
    
    print(f"\n📈 加仓过程模拟:")
    for i in range(1, 11):
        target_price = base_price * (1 + i * pyramid_interval)
        current_price = target_price  # 假设价格达到加仓条件
        
        # 计算当前盈利
        current_value = total_quantity * current_price
        invested = total_margin * leverage  # 总投资
        current_profit = current_value - invested
        
        # 加仓保证金 = 当前盈利的80%
        add_margin = current_profit * 0.8 if current_profit > 0 else 0
        
        if add_margin > 0:
            add_quantity = (add_margin * leverage) / current_price
            total_margin += add_margin
            total_quantity += add_quantity
            
            print(f"  第{i}次加仓:")
            print(f"    价格: ${current_price:,.2f}")
            print(f"    当前盈利: ${current_profit:,.2f}")
            print(f"    加仓保证金: ${add_margin:.2f}")
            print(f"    加仓数量: {add_quantity:.6f} BTC")
            print(f"    总保证金: ${total_margin:.2f}")
            print(f"    总数量: {total_quantity:.6f} BTC")
            print(f"    总仓位价值: ${total_quantity * current_price:,.2f}")
            print()
    
    print(f"🎯 最终结果:")
    print(f"  完成加仓次数: {i}")
    print(f"  最终价格: ${current_price:,.2f}")
    print(f"  总保证金: ${total_margin:.2f}")
    print(f"  总仓位数量: {total_quantity:.6f} BTC")
    print(f"  总仓位价值: ${total_quantity * current_price:,.2f}")
    print(f"  理论最大保证金: ~$220")
    
    if total_margin > 250:
        print(f"  ❌ 保证金计算错误: ${total_margin:.2f} > $250")
    else:
        print(f"  ✅ 保证金计算正确")

calculate_correct_margin()
