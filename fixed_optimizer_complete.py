import json
import numpy as np
from fixed_data_loader import test_data_loader
from real_ai_backtest import run_backtest

class FixedOptimizer:
    def __init__(self):
        self.results = []
    
    def optimize_parameters(self):
        print("🎯 修复版参数优化器")
        print("=" * 60)
        
        # 加载数据
        prices = test_data_loader()
        if not prices:
            print("❌ 无法加载数据")
            return None
        
        print(f"📊 使用 {len(prices)} 个价格点进行优化")
        
        # 参数组合
        param_combinations = [
            (10, 0.30), (15, 0.40), (20, 0.50),
            (25, 0.60), (30, 0.70), (12, 0.45),
            (18, 0.55), (22, 0.65), (28, 0.35)
        ]
        
        total_combinations = len(param_combinations)
        
        for i, (lookback, threshold) in enumerate(param_combinations, 1):
            print(f"\\n🔧 测试 {i}/{total_combinations}: lookback={lookback}, threshold={threshold:.2f}")
            
            result = run_backtest(
                prices=prices,
                lookback=lookback,
                threshold=threshold,
                initial_capital=10000
            )
            
            if result:
                self.results.append({
                    'lookback': lookback,
                    'threshold': threshold,
                    'total_return': result['total_return'],
                    'total_trades': result['total_trades'],
                    'win_rate': result.get('win_rate', 0),
                    'final_balance': result['final_balance']
                })
                
                print(f"✅ 结果: 收益率={result['total_return']:.2f}%, 交易={result['total_trades']}次, 胜率={result.get('win_rate', 0):.1f}%")
            
            progress = (i / total_combinations) * 100
            print(f"📈 进度: {progress:.1f}%")
        
        self.show_results()
        return self.get_best_params()
    
    def show_results(self):
        """显示优化结果"""
        if not self.results:
            print("❌ 没有优化结果")
            return
        
        # 按收益率排序
        sorted_results = sorted(self.results, key=lambda x: x['total_return'], reverse=True)
        
        print(f"\\n🏆 优化结果排行榜")
        print("=" * 70)
        
        for i, result in enumerate(sorted_results, 1):
            emoji = "💰" if i == 1 else "🔹"
            print(f"{i}. {emoji} Lookback: {result['lookback']}, Threshold: {result['threshold']:.2f}")
            print(f"   收益率: {result['total_return']:7.2f}% | 胜率: {result['win_rate']:5.1f}% | 交易: {result['total_trades']:3}次")
            print(f"   最终资金: ${result['final_balance']:,.2f}")
            print("-" * 70)
        
        self.save_results(sorted_results)
    
    def save_results(self, sorted_results):
        """保存优化结果"""
        output = {
            "optimization_time": "2025-10-12 16:00:00",
            "total_tests": len(sorted_results),
            "best_parameters": sorted_results[0] if sorted_results else {},
            "all_results": sorted_results
        }
        
        with open('optimization_results.json', 'w') as f:
            json.dump(output, f, indent=2)
        print("💾 优化结果已保存到: optimization_results.json")
    
    def get_best_params(self):
        """获取最佳参数"""
        if not self.results:
            return None
        
        best = max(self.results, key=lambda x: x['total_return'])
        print(f"\\n🎯 最佳参数: Lookback={best['lookback']}, Threshold={best['threshold']:.2f}")
        print(f"📈 最佳收益率: {best['total_return']:.2f}%")
        print(f"💪 交易次数: {best['total_trades']}次")
        
        return best

if __name__ == "__main__":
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
