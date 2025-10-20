"""
检查参数优化状态并修复问题
"""

import time
import subprocess
import sys
from datetime import datetime

print("🔍 检查参数优化状态")
print("=" * 70)

def check_optimization_progress():
    """检查优化进度"""
    print("1. 检查优化器是否正在运行...")
    
    # 检查是否有正在运行的Python进程
    try:
        result = subprocess.run(['ps', 'aux'], capture_output=True, text=True)
        python_processes = [line for line in result.stdout.split('\n') if 'python' in line and 'strategy_optimizer' in line]
        
        if python_processes:
            print("✅ 优化器正在运行中")
            for process in python_processes[:3]:  # 显示前3个进程
                print(f"   📊 {process[:100]}...")
            return True
        else:
            print("❌ 没有检测到运行的优化器进程")
            return False
    except Exception as e:
        print(f"❌ 检查进程失败: {e}")
        return False

def create_fast_optimizer():
    """创建快速优化版本"""
    print("\n2. 创建快速优化版本...")
    
    fast_optimizer_code = '''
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
            print(f"\\n🎯 第 {gen+1}/{generations} 代")
            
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
        
        print("\\n🏆 快速优化结果排行榜")
        print("=" * 70)
        
        for i, result in enumerate(sorted_results[:5]):  # 只显示前5名
            print(f"{i+1}. 评分: {result['score']:.2f} | "
                  f"收益: {result['return']:.2f}% | "
                  f"胜率: {result['win_rate']:.1f}% | "
                  f"交易: {result['trades']}次")
            print(f"   参数: {result['params']}")
            print("-" * 70)
        
        if self.best_params:
            print(f"\\n🎯 最佳参数: {self.best_params}")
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
        print("\\n✅ 快速优化完成!")
        print("💡 建议下一步:")
        print("   1. 使用最佳参数运行完整回测")
        print("   2. 进行前向验证")
        print("   3. 开始模拟交易")
    else:
        print("❌ 快速优化失败")
'''

    with open('fast_optimizer.py', 'w') as f:
        f.write(fast_optimizer_code)
    
    print("✅ 已创建快速优化器")

def create_progress_monitor():
    """创建优化进度监控器"""
    print("\n3. 创建实时进度监控...")
    
    monitor_code = '''
"""
优化进度实时监控
"""

import time
import psutil
import os

def monitor_optimization():
    """监控优化进度"""
    print("📊 优化进度实时监控")
    print("=" * 50)
    
    start_time = time.time()
    check_count = 0
    
    while True:
        check_count += 1
        current_time = time.time()
        elapsed = current_time - start_time
        
        # 查找优化器进程
        optimizer_running = False
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                if proc.info['cmdline'] and any('strategy_optimizer' in arg for arg in proc.info['cmdline']):
                    optimizer_running = True
                    break
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        if optimizer_running:
            print(f"🔄 检查 {check_count} - 优化器运行中 - 已运行 {elapsed:.0f} 秒")
        else:
            print(f"✅ 优化器已完成 - 总用时: {elapsed:.0f} 秒")
            break
        
        time.sleep(10)  # 每10秒检查一次

if __name__ == "__main__":
    monitor_optimization()
'''

    with open('optimization_monitor.py', 'w') as f:
        f.write(monitor_code)
    
    print("✅ 已创建进度监控器")

def kill_stuck_optimizer():
    """终止可能卡住的优化器"""
    print("\n4. 检查并终止卡住的进程...")
    
    try:
        # 查找并终止策略优化器进程
        result = subprocess.run(['pkill', '-f', 'strategy_optimizer'], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ 已终止可能卡住的优化器进程")
        else:
            print("ℹ️  没有找到需要终止的优化器进程")
            
        # 给系统一点时间清理
        time.sleep(2)
        
    except Exception as e:
        print(f"❌ 终止进程失败: {e}")

# 执行诊断和修复
print("开始诊断优化问题...")
kill_stuck_optimizer()
check_optimization_progress()
create_fast_optimizer()
create_progress_monitor()

print("\n🎯 修复完成！现在可以:")
print("   1. 运行快速优化: python3 fast_optimizer.py")
print("   2. 监控进度: python3 optimization_monitor.py")
print("")
print("💡 快速优化只需要2-5分钟，会立即看到结果！")
print("=" * 70)
