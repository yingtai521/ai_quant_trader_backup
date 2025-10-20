#!/usr/bin/env python3
"""
⚡ 快速回测 - 验证策略基本功能
"""

import time
import numpy as np

class QuickBacktester:
    def __init__(self):
        self.symbols = ['ADAUSDT', 'DOTUSDT', 'AVAXUSDT']
        self.results = {}
    
    def run_quick_test(self):
        """运行快速测试"""
        print("⚡ 运行快速回测验证...")
        
        try:
            from ultimate_fixed_strategy import UltimateMultiCoinStrategy
        except Exception as e:
            print(f"❌ 导入策略失败: {e}")
            return
        
        strategy = UltimateMultiCoinStrategy()
        
        for symbol in self.symbols:
            print(f"\n🔍 测试 {symbol}:")
            
            # 生成测试数据
            base_price = 10.0
            prices = [base_price * (1 + np.random.normal(0, 0.01)) for _ in range(100)]
            
            test_cases = [
                {'current_price': min(prices), 'price_history': prices},  # 低位
                {'current_price': max(prices), 'price_history': prices},  # 高位
                {'current_price': np.mean(prices), 'price_history': prices}  # 中位
            ]
            
            signals = []
            for i, data in enumerate(test_cases):
                signal = strategy.generate_signal(symbol, data)
                signals.append(signal)
                print(f"  情况{i+1}: {signal['action']} (置信度: {signal['confidence']:.1%})")
            
            self.results[symbol] = {
                'signals': signals,
                'has_buy': any(s['action'] == 'buy' for s in signals),
                'has_sell': any(s['action'] == 'sell' for s in signals)
            }
        
        # 总结
        print("\n📋 快速测试总结:")
        buy_symbols = [s for s, r in self.results.items() if r['has_buy']]
        sell_symbols = [s for s, r in self.results.items() if r['has_sell']]
        
        print(f"产生买入信号的币种: {len(buy_symbols)}/{len(self.symbols)}")
        print(f"产生卖出信号的币种: {len(sell_symbols)}/{len(self.symbols)}")
        
        if buy_symbols or sell_symbols:
            print("✅ 策略产生交易信号 - 功能正常")
        else:
            print("⚠️  策略未产生交易信号 - 需要检查参数")

if __name__ == "__main__":
    backtester = QuickBacktester()
    backtester.run_quick_test()
