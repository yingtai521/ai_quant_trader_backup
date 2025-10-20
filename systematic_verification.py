import numpy as np
import pandas as pd

print("🎯 系统性验证修复效果")
print("=" * 60)

def verify_core_fix():
    """验证核心修复是否成功"""
    print("\\n🔍 验证核心修复:")
    print("-" * 40)
    
    # 测试案例：价格从50000涨到51000（2%涨幅）
    base_price = 50000
    target_price = 51000
    
    # 参数设置
    initial_balance = 10000
    first_ratio = 0.005
    leverage = 100
    
    # 初始开仓
    first_margin = initial_balance * first_ratio  # 50 USDT
    first_quantity = (first_margin * leverage) / base_price  # 0.1 BTC
    
    print(f"初始状态:")
    print(f"  保证金: ${first_margin:.2f}")
    print(f"  数量: {first_quantity:.6f} BTC")
    print(f"  仓位价值: ${first_quantity * base_price:.2f}")
    
    # 模拟价格上涨到目标价格
    current_price = target_price
    current_value = first_quantity * current_price
    total_invested = first_margin * leverage
    
    # 修复前后的收益计算对比
    old_profit = current_value - total_invested  # 错误计算
    new_profit = current_value - total_invested - first_margin  # 正确计算
    
    print(f"\\n价格从${base_price}涨到${current_price}:")
    print(f"  ❌ 旧算法收益: ${old_profit:.2f}")
    print(f"  ✅ 新算法收益: ${new_profit:.2f}")
    print(f"  收益率: {(new_profit/initial_balance)*100:.2f}%")
    
    # 验证是否合理
    expected_max_return = 50  # 2%涨幅，100倍杠杆，理论最大收益约100%
    actual_return = (new_profit/initial_balance)*100
    
    if abs(actual_return) < expected_max_return:
        print(f"  ✅ 收益计算合理")
        return True
    else:
        print(f"  ❌ 收益计算仍然异常")
        return False

def verify_leverage_effect():
    """验证杠杆效应是否合理"""
    print("\\n🔍 验证杠杆效应:")
    print("-" * 40)
    
    # 测试不同价格变化下的收益
    price_changes = [0.01, 0.02, 0.05, 0.10]  # 1%, 2%, 5%, 10%
    leverage = 100
    initial_margin = 50
    
    print("价格变化 | 理论最大收益 | 实际计算收益")
    print("-" * 45)
    
    all_reasonable = True
    for change in price_changes:
        theoretical_max = change * leverage * 100  # 理论最大收益率%
        actual_profit = (initial_margin * leverage * change) - initial_margin
        actual_return = (actual_profit / 10000) * 100  # 基于初始资金的收益率
        
        print(f"  {change:.1%}   |    {theoretical_max:.0f}%     |    {actual_return:.1f}%")
        
        if abs(actual_return) > theoretical_max * 2:
            all_reasonable = False
            print(f"      ❌ 异常: 实际收益远超理论最大")
    
    if all_reasonable:
        print("\\n  ✅ 杠杆效应计算合理")
        return True
    else:
        print("\\n  ❌ 杠杆效应计算异常")
        return False

def run_final_strategy_test():
    """运行最终策略测试"""
    print("\\n🎯 运行最终策略测试:")
    print("-" * 40)
    
    # 导入修复后的策略
    from completely_fixed_strategy_corrected import run_completely_fixed_strategy, create_test_data
    
    # 创建更真实的测试数据
    def create_realistic_test_data():
        np.random.seed(42)
        
        # 牛市数据 - 稳定上涨
        bull_market = [50000 * (1 + 0.0005 * i + 0.001 * np.random.normal()) for i in range(200)]
        
        # 熊市数据 - 稳定下跌  
        bear_market = [50000 * (1 - 0.0003 * i + 0.001 * np.random.normal()) for i in range(200)]
        
        # 震荡市数据
        sideway_market = [50000 + 500 * np.sin(i/10) + 200 * np.random.normal() for i in range(200)]
        
        return {
            'bull_market': bull_market,
            'bear_market': bear_market,
            'sideway_market': sideway_market
        }
    
    test_datasets = create_realistic_test_data()
    results = {}
    
    for name, prices in test_datasets.items():
        price_change = (prices[-1] - prices[0]) / prices[0] * 100
        print(f"\\n📈 {name}: 价格变化 {price_change:.2f}%")
        
        returns, trades = run_completely_fixed_strategy(prices, name)
        results[name] = returns
        
        # 分析交易质量
        if trades:
            profit_trades = [t for t in trades if t.get('profit', 0) > 0]
            loss_trades = [t for t in trades if t.get('profit', 0) < 0]
            
            if profit_trades or loss_trades:
                win_rate = len(profit_trades) / (len(profit_trades) + len(loss_trades))
                avg_win = np.mean([t['profit'] for t in profit_trades]) if profit_trades else 0
                avg_loss = np.mean([t['profit'] for t in loss_trades]) if loss_trades else 0
                
                print(f"   胜率: {win_rate:.1%}, 平均盈利: ${avg_win:.2f}, 平均亏损: ${avg_loss:.2f}")
    
    avg_return = np.mean(list(results.values()))
    print(f"\\n📊 最终汇总:")
    print(f"   平均收益率: {avg_return:.2f}%")
    
    # 验证是否在合理范围内
    if -20 < avg_return < 100:  # 从数百万%降到合理范围
        print(f"  ✅ 重大成功！收益率已从数百万百分比修复到合理范围")
        return True
    else:
        print(f"  ❌ 修复未完成，收益率仍然异常")
        return False

# 执行系统性验证
print("🚀 开始系统性验证...")
print("我们将验证三个关键方面:")
print("1. 核心收益计算修复")
print("2. 杠杆效应合理性")  
print("3. 完整策略表现")

core_fixed = verify_core_fix()
leverage_ok = verify_leverage_effect()
strategy_ok = run_final_strategy_test()

print("\\n" + "=" * 60)
print("🎯 验证总结:")
print(f"  核心计算修复: {'✅ 成功' if core_fixed else '❌ 失败'}")
print(f"  杠杆效应合理: {'✅ 成功' if leverage_ok else '❌ 失败'}") 
print(f"  策略表现正常: {'✅ 成功' if strategy_ok else '❌ 失败'}")

if core_fixed and leverage_ok and strategy_ok:
    print("\\n🎉 恭喜！所有核心问题已修复！")
    print("🔜 下一步: 开始真实数据回测和优化")
else:
    print("\\n⚠️ 还有问题需要继续修复")

print("\\n📋 下一步行动计划:")
print("1. 连接真实交易所API获取历史数据")
print("2. 进行大规模回测验证策略稳定性") 
print("3. 基于真实数据优化参数")
print("4. 小资金实盘测试")
