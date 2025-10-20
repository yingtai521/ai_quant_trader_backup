import pandas as pd
import numpy as np
from datetime import datetime

print("🎯 策略优化建议报告")
print("=" * 60)

def analyze_strategy_performance():
    """分析策略表现并提供优化建议"""
    
    # 查找最新的回测结果文件
    import glob
    result_files = glob.glob('backtest_results_*.csv')
    
    if not result_files:
        print("❌ 未找到回测结果文件，请先运行回测")
        return
    
    # 使用最新的结果文件
    latest_file = max(result_files, key=os.path.getctime)
    print(f"📊 分析回测结果文件: {latest_file}")
    
    # 加载结果
    results_df = pd.read_csv(latest_file)
    
    print(f"\n📈 策略表现概览:")
    print(f"   测试案例数量: {len(results_df)}")
    print(f"   平均收益率: {results_df['strategy_return'].mean():.2f}%")
    print(f"   收益率范围: {results_df['strategy_return'].min():.2f}% 到 {results_df['strategy_return'].max():.2f}%")
    print(f"   盈利案例比例: {(results_df['strategy_return'] > 0).mean():.1%}")
    
    # 分析问题区域
    print(f"\n🔍 问题区域分析:")
    
    # 1. 胜率分析
    avg_win_rate = results_df['win_rate'].mean()
    print(f"   平均胜率: {avg_win_rate:.1%}")
    
    if avg_win_rate < 0.3:
        print("   ⚠️ 胜率过低，可能需要调整开仓条件或止损策略")
    elif avg_win_rate > 0.7:
        print("   ⚠️ 胜率过高，可能盈亏比较低，检查止盈策略")
    else:
        print("   ✅ 胜率在合理范围内")
    
    # 2. 盈亏比分析
    valid_profit_factors = results_df[results_df['profit_factor'] < 100]['profit_factor']  # 过滤极端值
    avg_profit_factor = valid_profit_factors.mean()
    print(f"   平均盈亏比: {avg_profit_factor:.2f}")
    
    if avg_profit_factor < 1.2:
        print("   ⚠️ 盈亏比较低，需要提高平均盈利或降低平均亏损")
    elif avg_profit_factor > 3.0:
        print("   ✅ 盈亏比优秀，策略有很好的风险回报比")
    else:
        print("   ✅ 盈亏比在合理范围内")
    
    # 3. 回撤分析
    avg_drawdown = results_df['max_drawdown'].mean()
    print(f"   平均最大回撤: {avg_drawdown:.2f}%")
    
    if avg_drawdown > 15:
        print("   ⚠️ 回撤过大，需要加强风险控制")
    elif avg_drawdown < 5:
        print("   ✅ 回撤控制优秀")
    else:
        print("   ✅ 回撤在可接受范围内")
    
    # 4. 交易频率分析
    avg_trades = results_df['trade_count'].mean()
    print(f"   平均交易次数: {avg_trades:.1f}")
    
    if avg_trades < 5:
        print("   ⚠️ 交易机会过少，可能需要调整开仓条件")
    elif avg_trades > 50:
        print("   ⚠️ 交易过于频繁，可能增加交易成本")
    else:
        print("   ✅ 交易频率适中")
    
    # 提供优化建议
    print(f"\n🎯 优化建议:")
    
    suggestions = []
    
    # 基于胜率的建议
    if avg_win_rate < 0.3:
        suggestions.append("提高开仓条件的严格性，只在趋势明确时开仓")
        suggestions.append("考虑增加过滤器，避免在震荡市中频繁交易")
    elif avg_win_rate > 0.7:
        suggestions.append("检查是否过早止盈，考虑让盈利交易运行更久")
        suggestions.append("评估止损设置是否过宽")
    
    # 基于盈亏比的建议
    if avg_profit_factor < 1.2:
        suggestions.append("优化止盈策略，提高盈利交易的收益")
        suggestions.append("收紧止损，降低亏损交易的损失")
        suggestions.append("考虑使用移动止损保护利润")
    
    # 基于回撤的建议
    if avg_drawdown > 15:
        suggestions.append("降低单笔交易的风险暴露（降低首单比例）")
        suggestions.append("添加最大回撤止损机制")
        suggestions.append("考虑在连续亏损后暂停交易")
    
    # 基于交易频率的建议
    if avg_trades < 5:
        suggestions.append("放宽开仓条件，增加交易机会")
        suggestions.append("考虑在更多时间框架上运行策略")
    elif avg_trades > 50:
        suggestions.append("收紧开仓条件，提高交易质量")
        suggestions.append("增加最小波动率要求，避免在平静市场中交易")
    
    # 显示建议
    if suggestions:
        for i, suggestion in enumerate(suggestions, 1):
            print(f"   {i}. {suggestion}")
    else:
        print("   ✅ 当前策略参数表现良好，建议继续观察")
    
    # 参数优化方向
    print(f"\n🔧 参数优化方向:")
    print("   1. 首单比例: 当前0.5%，可测试0.3%-1%范围")
    print("   2. 止损比例: 当前1%，可测试0.5%-2%范围") 
    print("   3. 止盈比例: 当前2%，可测试1%-4%范围")
    print("   4. 加仓间隔: 当前0.2%，可测试0.1%-0.5%范围")
    print("   5. 移动平均周期: 当前10/30，可测试5/20, 15/50等组合")
    
    print(f"\n💡 重要提醒:")
    print("   - 所有参数调整必须基于大量真实数据回测")
    print("   - 保持'牺牲胜率换取高盈亏比'的核心理念")
    print("   - 每次只调整一个参数，观察对策略表现的影响")
    print("   - 小资金实盘验证通过后再逐步增加资金")

# 执行分析
try:
    import os
    analyze_strategy_performance()
except Exception as e:
    print(f"❌ 分析过程中出现错误: {e}")
    print("\n💡 建议先运行 yfinance_backtest.py 生成回测结果")

print(f"\n🎯 下一步行动计划:")
print("   1. 分析回测结果，识别策略优缺点")
print("   2. 基于真实数据谨慎优化参数")
print("   3. 进行样本外测试验证优化效果") 
print("   4. 小资金实盘测试（$100-500）")
print("   5. 持续监控和优化")
