import numpy as np

def verify_correct_logic():
    """验证正确逻辑的计算"""
    
    print("✅ 验证正确加仓逻辑")
    print("=" * 50)
    
    # 初始参数
    initial_balance = 10000
    first_position_ratio = 0.005
    leverage = 100
    entry_price = 50000
    
    print("📋 加仓条件验证:")
    print(f"   初始开仓价: ${entry_price:,}")
    print(f"   加仓间隔: 每次上涨0.2%")
    print()
    
    # 计算每次加仓的目标价格
    pyramid_prices = []
    for i in range(10):
        target_increase = (i + 1) * 0.002  # 0.2%, 0.4%, ..., 2.0%
        target_price = entry_price * (1 + target_increase)
        pyramid_prices.append(target_price)
        print(f"   第{i+1}次加仓条件: 价格 ≥ ${target_price:,.2f} (上涨{target_increase*100:.1f}%)")
    
    print(f"\n🎯 关键验证:")
    print(f"   完成10次加仓所需涨幅: 2.0%")
    print(f"   对应价格: ${entry_price * 1.02:,.2f}")
    print(f"   不是之前的11%涨幅到$55,500")
    
    # 模拟加仓过程
    print(f"\n📈 模拟加仓过程 (价格从$50,000涨到$51,000):")
    
    current_price = 50000
    total_quantity = initial_balance * first_position_ratio * leverage / current_price
    total_margin = initial_balance * first_position_ratio
    total_position_value = total_quantity * current_price
    
    position_segments = [(total_quantity, current_price)]
    pyramid_count = 0
    
    # 价格逐步上涨到51000
    for price in np.linspace(50000, 51000, 11):  # 11个点，包括起点和终点
        current_price = price
        price_increase = (current_price - entry_price) / entry_price
        
        # 检查是否满足加仓条件
        if pyramid_count < 10:
            next_target = (pyramid_count + 1) * 0.002
            if price_increase >= next_target:
                # 计算加仓
                total_invested = sum(qty * price for qty, price in position_segments)
                current_value = total_quantity * current_price
                current_profit = current_value - total_invested
                add_margin = current_profit * 0.8
                add_quantity = (add_margin * leverage) / current_price
                
                total_quantity += add_quantity
                total_margin += add_margin
                position_segments.append((add_quantity, current_price))
                pyramid_count += 1
                
                print(f"   在${current_price:,.2f}进行第{pyramid_count}次加仓")
    
    print(f"\n📊 最终结果:")
    print(f"   完成加仓次数: {pyramid_count}/10")
    print(f"   总仓位价值: ${total_quantity * 51000:,.2f}")
    print(f"   总保证金: ${total_margin:.2f}")
    
    if pyramid_count == 10:
        print(f"   ✅ 验证成功: 在2%涨幅内完成了所有10次加仓")
    else:
        print(f"   ❌ 验证失败: 只完成了{pyramid_count}次加仓")

verify_correct_logic()
