import numpy as np

print("🔍 回到核心问题：保证金和收益计算错误")
print("=" * 60)

# 重新分析问题
print("📊 问题回顾:")
print("   - 初始保证金: $50")
print("   - 10次加仓后: $1,575.95 (31倍增长)")
print("   - 这明显错误！")

print("\n🎯 根本原因分析:")
print("   1. 我们在计算盈利时没有正确扣除已投入的保证金")
print("   2. 杠杆复利效应导致保证金指数级增长")
print("   3. 这导致了收益率报告的极端数值")

# 正确的数学推导
print("\n📐 正确的数学推导:")
print("   初始状态:")
print("     - 保证金: $50")
print("     - 杠杆: 100倍") 
print("     - 实际仓位价值: $5,000")
print("     - 数量: 0.1 BTC")

print("\n   第一次加仓条件:")
print("     - 价格上涨0.2%到$50,100")
print("     - 当前市值: 0.1 × $50,100 = $5,010")
print("     - 正确盈利计算:")
print("        盈利 = 当前市值 - 初始投资 - 已投入保证金")
print("            = $5,010 - $5,000 - $50 = -$40 (实际上亏损!)")
print("     - ❌ 但我们之前计算为盈利$10")

print("\n🛠️ 立即修复:")
print("   在加仓条件中，必须使用净收益而不是总收益")

# 创建完全修复的版本
def truly_fixed_calculation():
    print("\n🎯 完全修复的计算:")
    print("=" * 40)
    
    # 参数
    initial_balance = 10000
    first_ratio = 0.005
    leverage = 100
    base_price = 50000
    pyramid_interval = 0.002
    
    # 初始开仓
    first_margin = initial_balance * first_ratio  # 50 USDT
    first_quantity = (first_margin * leverage) / base_price  # 0.1 BTC
    
    total_margin = first_margin
    total_quantity = first_quantity
    total_invested = first_margin * leverage  # 5000 USDT
    
    print(f"初始状态:")
    print(f"  保证金: ${first_margin:.2f}")
    print(f"  数量: {first_quantity:.6f} BTC")
    print(f"  总投资: ${total_invested:.2f}")
    
    # 修复的加仓逻辑
    for i in range(1, 11):
        current_price = base_price * (1 + i * pyramid_interval)
        
        # 当前总市值
        current_value = total_quantity * current_price
        
        # 🔧 关键修复：正确计算净收益
        # 净收益 = 当前市值 - 总投资 - 总保证金
        net_profit = current_value - total_invested - total_margin
        
        print(f"\n第{i}次加仓检查 (价格: ${current_price:,.2f}):")
        print(f"  当前市值: ${current_value:.2f}")
        print(f"  总投资: ${total_invested:.2f}")
        print(f"  总保证金: ${total_margin:.2f}")
        print(f"  净收益: ${net_profit:.2f}")
        
        if net_profit > 0:
            # 加仓保证金 = 净收益的80%
            add_margin = net_profit * 0.8
            add_quantity = (add_margin * leverage) / current_price
            
            total_margin += add_margin
            total_quantity += add_quantity
            total_invested += add_margin * leverage
            
            print(f"  ✅ 执行加仓:")
            print(f"     加仓保证金: ${add_margin:.2f}")
            print(f"     加仓数量: {add_quantity:.6f} BTC")
            print(f"     总保证金: ${total_margin:.2f}")
        else:
            print(f"  ❌ 不满足加仓条件 (净收益≤0)")
            break
    
    print(f"\n📊 最终结果:")
    print(f"  完成加仓次数: {i if net_profit > 0 else i-1}")
    print(f"  总保证金: ${total_margin:.2f}")
    print(f"  总数量: {total_quantity:.6f} BTC")
    
    # 验证合理性
    if total_margin < 100:
        print(f"  ✅ 保证金计算合理")
    else:
        print(f"  ❌ 保证金计算仍有问题")

# 运行修复
truly_fixed_calculation()

print("\n🔧 现在创建完全修复的策略版本...")
