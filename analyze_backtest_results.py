#!/usr/bin/env python3
"""
📈 回测结果分析工具
分析大规模回测生成的结果文件
"""

import json
import glob
import os
from datetime import datetime

class ResultsAnalyzer:
    def __init__(self):
        self.results_files = self.find_results_files()
    
    def find_results_files(self):
        """查找回测结果文件"""
        return glob.glob("backtest_results_8coins_*.json")
    
    def analyze_latest_results(self):
        """分析最新的回测结果"""
        if not self.results_files:
            print("❌ 没有找到回测结果文件")
            return
        
        # 按时间排序，取最新的文件
        latest_file = max(self.results_files, key=os.path.getctime)
        print(f"📊 分析最新回测结果: {latest_file}")
        
        with open(latest_file, 'r') as f:
            data = json.load(f)
        
        print("\n🎯 回测结果总览")
        print("=" * 50)
        print(f"测试时间: {data['timestamp']}")
        print(f"测试币种数量: {len(data['symbols_tested'])}")
        print(f"总交易次数: {data['total_trades']}")
        print(f"成功交易次数: {data['successful_trades']}")
        print(f"总体成功率: {data['overall_success_rate']:.1%}")
        
        print("\n📈 各币种表现:")
        for symbol, result in data['detailed_results'].items():
            print(f"  {symbol}: {result['trades']}次交易, 成功率: {result['success_rate']:.1%}")
        
        # 策略有效性评估
        zero_trade_symbols = [s for s, r in data['detailed_results'].items() if r['trades'] == 0]
        if zero_trade_symbols:
            print(f"\n⚠️  需要关注的币种: {zero_trade_symbols} (零交易)")
        else:
            print(f"\n✅ 所有币种都产生了交易")
        
        # 盘口过滤效果
        total_filtered = 0
        total_signals = 0
        
        for symbol_result in data['detailed_results'].values():
            for trade in symbol_result['details']:
                total_signals += 1
                if trade.get('reason') == 'poor_order_book':
                    total_filtered += 1
        
        if total_signals > 0:
            filter_rate = total_filtered / total_signals
            print(f"📊 盘口过滤效果: {filter_rate:.1%} 的信号被过滤")
        
        return data

if __name__ == "__main__":
    analyzer = ResultsAnalyzer()
    results = analyzer.analyze_latest_results()
    
    if results:
        print("\n🎉 分析完成！")
        print("💡 基于分析结果，可以进一步优化策略参数")
