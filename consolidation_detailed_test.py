#!/usr/bin/env python3
"""
详细测试横盘退出机制在实际回测中的表现
"""

import sys
import os
import json
sys.path.append(os.getcwd())

try:
    # 导入回测框架
    from multi_timeframe_backtest import MultiTimeframeBacktester
    
    print("🎯 横盘退出机制详细测试")
    print("=" * 60)
    
    # 创建回测实例
    backtester = MultiTimeframeBacktester()
    
    # 运行单个币种的详细回测
    print("运行BTC/USDT回测，重点关注横盘退出...")
    results = backtester.run_single_backtest('BTC/USDT', '1h', 30)
    
    # 分析结果中的横盘退出
    print("\n📊 回测结果分析:")
    print(f"总交易次数: {results.get('total_trades', 0)}")
    print(f"总利润: ${results.get('total_profit', 0):.2f}")
    
    # 检查是否有横盘退出
    trades = results.get('trades', [])
    consolidation_exits = [t for t in trades if t.get('exit_reason') == 'consolidation_exit']
    
    print(f"横盘退出次数: {len(consolidation_exits)}")
    
    if consolidation_exits:
        print("\n📈 横盘退出交易详情:")
        for i, trade in enumerate(consolidation_exits, 1):
            print(f"  {i}. 符号: {trade.get('symbol')}")
            print(f"     入场价格: ${trade.get('entry_price', 0):.2f}")
            print(f"     出场价格: ${trade.get('exit_price', 0):.2f}")
            print(f"     利润: ${trade.get('profit', 0):.2f}")
            print(f"     持仓时间: {trade.get('holding_period', 0)}小时")
            print(f"     加仓次数: {trade.get('add_count', 0)}")
    
    # 检查横盘退出对整体性能的影响
    if trades:
        consolidation_profits = sum(t.get('profit', 0) for t in consolidation_exits)
        other_profits = sum(t.get('profit', 0) for t in trades if t.get('exit_reason') != 'consolidation_exit')
        
        print(f"\n💰 横盘退出利润: ${consolidation_profits:.2f}")
        print(f"💰 其他退出利润: ${other_profits:.2f}")
        print(f"📊 横盘退出占比: {len(consolidation_exits)/len(trades)*100:.1f}%")
    
    print("\n" + "=" * 60)
    print("🎉 横盘退出机制详细测试完成！")
    
except Exception as e:
    print(f"❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()

