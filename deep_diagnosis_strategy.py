import numpy as np

def diagnose_strategy_issue():
    """深入诊断策略问题"""
    
    print("🔍 深入诊断策略问题")
    print("=" * 60)
    
    # 您的策略核心参数
    initial_balance = 10000
    first_position_ratio = 0.005  # 0.5%
    leverage = 100
    price = 50000
    
    print("📊 策略参数:")
    print(f"   初始资金: ${initial_balance:,}")
    print(f"   首单比例: {first_position_ratio:.1%}")
    print(f"   杠杆倍数: {leverage}x")
    print(f"   初始价格: ${price:,}")
    
    # 计算首单
    first_margin = initial_balance * first_position_ratio
    first_position_value = first_margin * leverage
    first_quantity = first_position_value / price
    
    print(f"\n🎯 首单计算:")
    print(f"   首单保证金: ${first_margin:.2f}")
    print(f"   首单仓位价值: ${first_position_value:.2f}")
    print(f"   首单数量: {first_quantity:.6f} BTC")
    
    # 模拟加仓过程
    print(f"\n📈 加仓过程模拟 (价格每上涨0.2%加仓):")
    
    current_price = price
    total_quantity = first_quantity
    total_margin = first_margin
    total_position_value = first_position_value
    
    position_segments = [(first_quantity, current_price)]
    
    for i in range(10):
        # 价格上涨0.2%
        current_price = current_price * 1.002
        
        # 计算当前总价值
        current_total_value = total_quantity * current_price
        total_invested = sum(qty * price for qty, price in position_segments)
        current_profit = current_total_value - total_invested
        
        # 加仓计算
        add_margin = current_profit * 0.8
        add_quantity = (add_margin * leverage) / current_price
        add_position_value = add_quantity * current_price
        
        # 更新 totals
        total_quantity += add_quantity
        total_margin += add_margin
        total_position_value += add_position_value
        position_segments.append((add_quantity, current_price))
        
        print(f"   加仓{i+1}:")
        print(f"     价格: ${current_price:.2f}")
        print(f"     当前盈利: ${current_profit:.2f}")
        print(f"     加仓保证金: ${add_margin:.2f}")
        print(f"     加仓数量: {add_quantity:.6f} BTC")
        print(f"     加仓价值: ${add_position_value:.2f}")
        print(f"     总数量: {total_quantity:.6f} BTC")
        print(f"     总仓位价值: ${total_position_value:.2f}")
        print(f"     总保证金: ${total_margin:.2f}")
        print()
    
    # 验证最终结果
    print(f"📊 最终仓位统计:")
    print(f"   总BTC数量: {total_quantity:.6f}")
    print(f"   总仓位价值: ${total_position_value:,.2f}")
    print(f"   总保证金: ${total_margin:.2f}")
    print(f"   实际杠杆: {total_position_value / total_margin:.1f}x")
    
    # 计算潜在盈亏
    print(f"\n💰 潜在盈亏分析:")
    price_increase_1pct = current_price * 1.01
    price_increase_5pct = current_price * 1.05
    price_increase_10pct = current_price * 1.10
    
    profit_1pct = (price_increase_1pct - current_price) * total_quantity
    profit_5pct = (price_increase_5pct - current_price) * total_quantity
    profit_10pct = (price_increase_10pct - current_price) * total_quantity
    
    print(f"   价格上涨1% 盈利: ${profit_1pct:,.2f} ({profit_1pct/initial_balance*100:.2f}%)")
    print(f"   价格上涨5% 盈利: ${profit_5pct:,.2f} ({profit_5pct/initial_balance*100:.2f}%)")
    print(f"   价格上涨10% 盈利: ${profit_10pct:,.2f} ({profit_10pct/initial_balance*100:.2f}%)")
    
    return total_position_value, total_margin

# 运行诊断
total_value, total_margin = diagnose_strategy_issue()

print("\n🎯 问题分析:")
print("   如果总仓位价值远超过预期，说明加仓逻辑有问题")
print("   预期: 加仓10次后总仓位价值约 $22,000")
print(f"   实际: 加仓10次后总仓位价值 ${total_value:,.2f}")
