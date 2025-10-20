"""
修复版优化器 - 使用修复的数据加载器
"""

import numpy as np
from fixed_data_loader import FixedDataLoader
from ai_strategy_fixed import AIStrategy
from config import Config
import time

class FixedOptimizer:
    def __init__(self):
        self.data_loader = FixedDataLoader()
        self.results = []
        self.best_params = None
        
    def run_backtest(self, prices, lookback_period=20, signal_threshold=0.5):
        """运行回测"""
        if len(prices) < 100:
            print("❌ 数据不足")
            return None
        
        balance = 10000
        positions = []  # (entry_price, shares)
        trades = []
        equity_curve = []
        
        print(f"🔧 回测参数: lookback={lookback_period}, threshold={signal_threshold}")
        
        for i in range(len(prices)):
            if i < lookback_period:
                equity_curve.append(balance)
                continue
            
            current_price = prices[i]
            historical = prices[i-lookback_period:i]
            
            # 使用AI策略
            try:
                config = Config()
                strategy = AIStrategy(config)
                signal_result = strategy.should_open_position(historical, current_price)
                
                if isinstance(signal_result, tuple):
                    should_buy, confidence, message = signal_result
                else:
                    should_buy = signal_result
                    confidence = 0.5
                    message = "默认信号"
                
                # 开仓逻辑
                if should_buy and len(positions) < 10 and balance > 100:
                    position_size = balance * 0.005  # 0.5%首仓
                    shares = position_size / current_price
                    positions.append((current_price, shares))
                    balance -= position_size
                    trades.append(('BUY', current_price, position_size, confidence))
                
                # 止损逻辑
                new_positions = []
                for entry_price, shares in positions:
                    profit_ratio = (current_price - entry_price) / entry_price
                    
                    if profit_ratio <= -0.01:  # 1%止损
                        balance += shares * current_price
                        profit_loss = shares * (current_price - entry_price)
                        trades.append(('SELL', current_price, profit_loss, '止损'))
                    else:
                        new_positions.append((entry_price, shares))
                
                positions = new_positions
                
            except Exception as e:
                # 如果AI策略出错，使用简单逻辑
                avg_price = np.mean(historical)
                if current_price > avg_price * 1.02 and len(positions) < 10 and balance > 100:
                    position_size = balance * 0.005
                    shares = position_size / current_price
                    positions.append((current_price, shares))
                    balance -= position_size
                    trades.append(('BUY', current_price, position_size, 0.5))
            
            # 计算当前权益
            current_equity = balance + sum(shares * current_price for _, shares in positions)
            equity_curve.append(current_equity)
        
        # 计算结果
        final_equity = equity_curve[-1] if equity_curve else balance
        total_return = (final_equity - 10000) / 10000 * 100
        
        # 分析交易
        buy_trades = [t for t in trades if t[0] == 'BUY']
        sell_trades = [t for t in trades if t[0] == 'SELL']
        winning_trades = [t for t in sell_trades if t[2] > 0]
        losing_trades = [t for t in sell_trades if t[2] < 0]
        
        win_rate = len(winning_trades) / len(sell_trades) * 100 if sell_trades else 0
        
        return {
            'lookback_period': lookback_period,
            'signal_threshold': signal_threshold,
            'total_return': total_return,
            'final_balance': final_equity,
            'total_trades': len(trades),
            'buy_trades': len(buy_trades),
            'sell_trades': len(sell_trades),
            'win_rate': win_rate,
            'winning_trades': len(winning_trades),
            'losing_trades': len(losing_trades)
        }
    
    def optimize_parameters(self):
        """优化参数"""
        print("🚀 启动参数优化")
        print("=" * 60)
        
        # 加载数据
        prices = self.data_loader.load_all_data()
        
        if len(prices) < 100:
            print("❌ 数据不足，无法优化")
            return None
        
        print(f"📊 使用 {len(prices)} 个价格点进行优化")
        
        # 测试参数组合
        param_combinations = [
            # (lookback_period, signal_threshold)
            (10, 0.3), (15, 0.4), (20, 0.5),
            (25, 0.6), (30, 0.7), (12, 0.45),
            (18, 0.55), (22, 0.65), (28, 0.35)
        ]
        
        start_time = time.time()
        
        for i, (lookback, threshold) in enumerate(param_combinations):
            print(f"\\n🔧 测试 {i+1}/{len(param_combinations)}: lookback={lookback}, threshold={threshold:.2f}")
            
            result = self.run_backtest(prices, lookback, threshold)
            
            if result:
                self.results.append(result)
                
                status = "✅" if result['total_return'] > 0 else "❌"
                print(f"{status} 结果: 收益率={result['total_return']:.2f}%, "
                      f"交易={result['total_trades']}次, 胜率={result['win_rate']:.1f}%")
            
            # 显示进度
            progress = (i + 1) / len(param_combinations) * 100
            elapsed = time.time() - start_time
            print(f"📈 进度: {progress:.1f}% - 已用时间: {elapsed:.1f}秒")
        
        # 显示优化结果
        self.show_results()
        
        return self.best_params
    
    def show_results(self):
        """显示优化结果"""
        if not self.results:
            print("❌ 没有优化结果")
            return
        
        # 按收益率排序
        sorted_results = sorted(self.results, key=lambda x: x['total_return'], reverse=True)
        
        print("\\n🏆 优化结果排行榜")
        print("=" * 70)
        
        for i, result in enumerate(sorted_results):
            status = "💰" if result['total_return'] > 0 else "💸"
            print(f"{i+1}. {status} Lookback: {result['lookback_period']}, "
                  f"Threshold: {result['signal_threshold']:.2f}")
            print(f"   收益率: {result['total_return']:7.2f}% | "
                  f"胜率: {result['win_rate']:5.1f}% | "
                  f"交易: {result['total_trades']:3d}次")
            print(f"   最终资金: ${result['final_balance']:,.2f}")
            print("-" * 70)
        
        best = sorted_results[0]
        self.best_params = {
            'lookback_period': best['lookback_period'],
            'signal_threshold': best['signal_threshold']
        }
        
        print(f"🎯 最佳参数: Lookback={best['lookback_period']}, Threshold={best['signal_threshold']:.2f}")
        print(f"📈 最佳收益率: {best['total_return']:.2f}%")
        print(f"💪 交易次数: {best['total_trades']}次")
        
        # 保存结果
        self.save_results(sorted_results)
    
    def save_results(self, results):
        """保存优化结果"""
        output = {
            'optimization_time': time.time(),
            'best_params': self.best_params,
            'all_results': results,
            'summary': {
                'total_tests': len(results),
                'best_return': results[0]['total_return'],
                'average_return': np.mean([r['total_return'] for r in results]),
                'positive_returns': len([r for r in results if r['total_return'] > 0])
            }
        }
        
        filename = f"optimization_results_{int(time.time())}.json"
        with open(filename, 'w') as f:
            json.dump(output, f, indent=2)
        
        print(f"💾 优化结果已保存到: {filename}")

if __name__ == "__main__":
    print("🎯 修复版参数优化器")
    print("=" * 60)
    
    optimizer = FixedOptimizer()
    best_params = optimizer.optimize_parameters()
    
    if best_params:
        print(f"\\n✅ 优化完成!")
        print(f"💡 最佳参数: {best_params}")
        print("\\n🚀 下一步:")
        print("   1. 使用最佳参数进行详细回测")
        print("   2. 进行前向验证")
        print("   3. 开始模拟交易")
    else:
        print("\\n❌ 优化失败，请检查数据和策略逻辑")
