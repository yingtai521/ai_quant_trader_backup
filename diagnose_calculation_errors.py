import numpy as np

print("🔍 诊断计算错误")
print("=" * 50)

def test_basic_calculations():
    """测试基础数学计算"""
    print("📊 基础计算验证:")
    print("-" * 30)
    
    # 测试案例
    initial_balance = 10000
    leverage = 100
    price = 50000
    position_ratio = 0.005
    
    # 计算保证金和仓位
    margin = initial_balance * position_ratio
    quantity = (margin * leverage) / price
    
    print(f"初始资金: ${initial_balance}")
    print(f"保证金: ${margin}")
    print(f"杠杆: {leverage}x")
    print(f"仓位数量: {quantity:.6f} BTC")
    print(f"仓位价值: ${quantity * price:.2f}")
    
    # 测试盈亏计算
    new_price = 49000  # 下跌2%
    profit_loss = (new_price - price) * quantity
    return_pct = (profit_loss / initial_balance) * 100
    
    print(f"\n价格从${price}跌到${new_price}:")
    print(f"盈亏金额: ${profit_loss:.2f}")
    print(f"收益率: {return_pct:.2f}%")
    
    # 验证最大可能损失
    max_loss_pct = -100  # 理论上最大损失100%
    if return_pct < max_loss_pct:
        print(f"❌ 计算错误: 收益率{return_pct:.2f}% < 理论最大损失{max_loss_pct}%")
        return False
    else:
        print(f"✅ 基础计算正确")
        return True

def analyze_trade_patterns():
    """分析交易模式"""
    print(f"\n📈 交易模式分析:")
    print("-" * 30)
    
    # 从您提供的日志中提取关键信息
    print("从交易日志中观察到:")
    print("  • 大多数交易只有1-2次加仓")
    print("  • 没有看到完整的10次加仓金字塔")
    print("  • 止损频繁，止盈稀少")
    print("  • 盈亏金额普遍较小")
    
    # 关键问题
    print(f"\n🎯 核心问题识别:")
    print("  1. 开仓条件过于敏感，在震荡市中频繁交易")
    print("  2. 止损设置过紧，容易被市场噪音触发")
    print("  3. 加仓条件过于苛刻，很少能完成完整金字塔")
    print("  4. 没有有效区分趋势行情和震荡行情")

def check_leverage_effect():
    """检查杠杆效应"""
    print(f"\n💰 杠杆效应验证:")
    print("-" * 30)
    
    # 测试不同价格变化下的理论收益
    price_changes = [-0.01, -0.02, -0.05, -0.10]  # -1%, -2%, -5%, -10%
    leverage = 100
    
    for change in price_changes:
        theoretical_return = change * leverage * 100  # 理论收益率%
        print(f"价格变化 {change:.1%}: 理论最大收益 {theoretical_return:.0f}%")
        
        if theoretical_return < -100:
            print(f"  ❌ 异常: 理论收益低于-100%")

# 运行诊断
basic_ok = test_basic_calculations()
analyze_trade_patterns() 
check_leverage_effect()

print(f"\n�� 诊断总结:")
print("  您的直觉完全正确！回测结果存在严重问题")
print("  我们需要重新检查策略的核心逻辑")
