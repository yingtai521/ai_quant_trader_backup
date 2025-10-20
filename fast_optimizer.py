
"""
快速参数优化器 - 减少测试次数，加快结果产出
"""

import numpy as np
from massive_backtest import MassiveBacktestData
from ai_strategy_fixed import AIStrategy
from config import Config
import time

class FastStrategyOptimizer:
    def __init__(self):
        self.backtester = MassiveBacktestData()
        self.best_params = None
        self.optimization_results = []
        self.start_time = time.time()
    
    def print_progress(self, generation, current, total, score=None):
        """打印优化进度"""
        elapsed = time.time() - self.start_time
        progress = (generation * total + current) / (3 * 5) * 100  # 3代 * 5个参数
        
        progress_bar = "[" + "█" * int(progress/5) + " " * (20 - int(progress/5)) + "]"
        
        status = f"第{generation+1}代 - 测试{current+1}/{total}"
        if score:
            status += f" - 评分: {score:.2f}"
        
        print(f"🔄 {progress_bar} {progress:.1f}% - {status} - 用时: {elapsed:.1f}秒")
    
    def optimize_parameters_fast(self, param_ranges, generations=3, tests_per_gen=5):
        """快速优化参数"""
        print("🚀 启动快速参数优化")
        print(f"📊 配置: {generations}代 × {tests_per_gen}测试 = {generations * tests_per_gen}次回测")
        print("=" * 60)
        
        best_score = -float('inf')
        
        for gen in range(generations):
            print(f"\n🎯 第 {gen+1}/{generations} 代")
            
            for test_num in range(tests_per_gen):
                # 生成随机参数
                params = {}
                for param, range_val in param_ranges.items():
                    if isinstance(range_val[0], int):
                        params[param] = np.random.randint(range_val[0], range_val[1])
                    else:
                        params[param] = np.random.uniform(range_val[0], range_val[1])
                
                # 创建策略
                config = Config()
                base_strategy = AIStrategy(config)
                
                # 运行快速回测（使用较少数据）
                try:
                    # 修改为使用较少数据加快速度
                    original_method = self.backtester.get_large_historical_data
                    self.backtester.get_large_historical_data = lambda symbol='BTCUSDT', interval='1h', days=90: original_method(symbol, interval, 90)  # 只用90天数据
                    
                    results = self.backtester.run_massive_backtest(base_strategy)
                    
                    # 恢复原方法
                    self.backtester.get_large_historical_data = original_method
                    
                    if results and results['total_trades'] > 5:  # 至少5次交易
                        # 简化评分
                        score = results['total_return'] + (results['win_rate'] * 0.1 if results.get('win_rate') else 0)
                        
                        self.optimization_results.append({
                            'params': params.copy(),
                            'score': score,
                            'return': results['total_return'],
                            'win_rate': results.get('win_rate', 0),
                            'trades': results['total_trades']
                        })
                        
                        if score > best_score:
                            best_score = score
                            self.best_params = params.copy()
                            print(f"🎉 新最佳! 评分: {score:.2f}, 收益: {results['total_return']:.2f}%")
                    
                    self.print_progress(gen, test_num, tests_per_gen, score if 'score' in locals() else None)
                    
                except Exception as e:
                    print(f"❌ 测试失败: {e}")
                    self.print_progress(gen, test_num, tests_per_gen)
                    continue
        
        return self.best_params
    
    def display_final_results(self):
        """显示最终结果"""
        if not self.optimization_results:
            print("❌ 没有优化结果")
            return
        
        # 按评分排序
        sorted_results = sorted(self.optimization_results, key=lambda x: x['score'], reverse=True)
        
        print("\n🏆 快速优化结果排行榜")
        print("=" * 70)
        
        for i, result in enumerate(sorted_results[:5]):  # 只显示前5名
            print(f"{i+1}. 评分: {result['score']:.2f} | "
                  f"收益: {result['return']:.2f}% | "
                  f"胜率: {result['win_rate']:.1f}% | "
                  f"交易: {result['trades']}次")
            print(f"   参数: {result['params']}")
            print("-" * 70)
        
        if self.best_params:
            print(f"\n🎯 最佳参数: {self.best_params}")
            print(f"📈 最佳评分: {sorted_results[0]['score']:.2f}")
            return self.best_params
        return None

# 定义简化的参数搜索范围
fast_param_ranges = {
    'lookback_period': (10, 30),           # 缩小范围
    'signal_threshold': (0.4, 0.7),        # 缩小范围
}

if __name__ == "__main__":
    print("🚀 启动快速参数优化")
    print("💡 使用90天数据，3代×5测试，总共15次回测")
    print("⏰ 预计时间: 2-5分钟")
    print("=" * 70)
    
    optimizer = FastStrategyOptimizer()
    
    # 运行快速优化
    best_params = optimizer.optimize_parameters_fast(fast_param_ranges, generations=3, tests_per_gen=5)
    
    # 显示结果
    final_best = optimizer.display_final_results()
    
    if final_best:
        print("\n✅ 快速优化完成!")
        print("💡 建议下一步:")
        print("   1. 使用最佳参数运行完整回测")
        print("   2. 进行前向验证")
        print("   3. 开始模拟交易")
    else:
        print("❌ 快速优化失败")
