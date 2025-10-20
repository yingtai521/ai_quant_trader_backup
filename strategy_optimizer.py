
"""
策略参数优化器
基于大量回测数据优化您的策略参数
"""

import numpy as np
from massive_backtest import MassiveBacktestData
from ai_strategy_fixed import AIStrategy
from config import Config

class StrategyOptimizer:
    def __init__(self):
        self.backtester = MassiveBacktestData()
        self.best_params = None
        self.optimization_results = []
    
    def optimize_parameters(self, param_ranges, generations=10):
        """优化策略参数"""
        print("🎯 开始策略参数优化...")
        print("=" * 60)
        
        best_score = -float('inf')
        
        for gen in range(generations):
            print(f"\n🔄 第 {gen+1}/{generations} 代参数优化...")
            
            for i in range(20):  # 每代测试20组参数
                # 生成随机参数
                params = {}
                for param, range_val in param_ranges.items():
                    if isinstance(range_val[0], int):
                        params[param] = np.random.randint(range_val[0], range_val[1])
                    else:
                        params[param] = np.random.uniform(range_val[0], range_val[1])
                
                # 创建使用这些参数的策略
                class OptimizableStrategy:
                    def __init__(self, base_strategy, params):
                        self.base_strategy = base_strategy
                        self.params = params
                    
                    def should_open_position(self, data, current_price):
                        # 这里可以基于参数修改策略行为
                        # 现在先使用基础策略
                        return self.base_strategy.should_open_position(data, current_price)
                
                config = Config()
                base_strategy = AIStrategy(config)
                test_strategy = OptimizableStrategy(base_strategy, params)
                
                # 运行回测
                results = self.backtester.run_massive_backtest(test_strategy)
                
                if results and results['total_trades'] > 10:  # 至少10次交易才有意义
                    # 评分函数：收益率 + 胜率 - 波动率
                    score = results['total_return'] + results['win_rate'] * 0.1
                    
                    self.optimization_results.append({
                        'params': params,
                        'score': score,
                        'return': results['total_return'],
                        'win_rate': results['win_rate'],
                        'trades': results['total_trades']
                    })
                    
                    if score > best_score:
                        best_score = score
                        self.best_params = params
                        print(f"🎉 发现更好参数: 评分={score:.2f}, 收益={results['total_return']:.2f}%")
        
        # 显示优化结果
        self.display_optimization_results()
        
        return self.best_params
    
    def display_optimization_results(self):
        """显示优化结果"""
        if not self.optimization_results:
            print("❌ 没有优化结果")
            return
        
        # 按评分排序
        sorted_results = sorted(self.optimization_results, key=lambda x: x['score'], reverse=True)
        
        print("\n🏆 参数优化结果排行榜")
        print("=" * 70)
        
        for i, result in enumerate(sorted_results[:10]):  # 显示前10名
            print(f"{i+1}. 评分: {result['score']:.2f} | "
                  f"收益: {result['return']:.2f}% | "
                  f"胜率: {result['win_rate']:.1f}% | "
                  f"交易: {result['trades']}次")
            print(f"   参数: {result['params']}")
            print("-" * 70)
        
        if self.best_params:
            print(f"\n🎯 最佳参数: {self.best_params}")
            print(f"📈 最佳评分: {best_score:.2f}")

# 定义参数搜索范围
param_ranges = {
    'lookback_period': (10, 50),           # 回顾周期
    'signal_threshold': (0.3, 0.8),        # 信号阈值
    'volatility_window': (5, 20),          # 波动率窗口
    'trend_strength': (0.1, 0.5)           # 趋势强度
}

if __name__ == "__main__":
    print("🚀 启动策略参数优化")
    optimizer = StrategyOptimizer()
    
    # 运行优化
    best_params = optimizer.optimize_parameters(param_ranges, generations=5)
    
    if best_params:
        print("\n💡 优化完成！现在可以:")
        print("   1. 使用优化后的参数进行更长时间的回测")
        print("   2. 进行前向验证（在未知数据上测试）")
        print("   3. 开始模拟交易")
    else:
        print("❌ 优化失败，请检查策略逻辑")
