"""
本地优化器 - 不依赖网络连接
使用本地数据文件进行优化
"""

import pandas as pd
import numpy as np
import json
import glob
from datetime import datetime, timedelta

class LocalOptimizer:
    def __init__(self):
        self.results = []
        
    def get_local_data(self):
        """使用本地数据文件"""
        print("📁 搜索本地数据文件...")
        data_files = glob.glob("market_data_*.json") + glob.glob("real_market_data_*.json")
        
        if data_files:
            print(f"✅ 找到 {len(data_files)} 个数据文件")
            # 使用最新的数据文件
            latest_file = sorted(data_files)[-1]
            return self.load_data_file(latest_file)
        else:
            print("❌ 没有找到数据文件，生成高质量本地数据")
            return self.generate_realistic_data()
    
    def load_data_file(self, filename):
        """加载数据文件"""
        try:
            with open(filename, 'r') as f:
                data = json.load(f)
            
            if 'collected_data' in data:
                prices = [point['market_data']['close'] for point in data['collected_data'] 
                         if 'market_data' in point and 'close' in point['market_data']]
                return prices[:500]  # 使用前500个数据点加快速度
            return []
        except:
            return self.generate_realistic_data()
    
    def generate_realistic_data(self):
        """生成更真实的测试数据"""
        print("📊 生成真实市场特征数据...")
        np.random.seed(42)
        
        # 真实市场特征：趋势 + 波动 + 均值回归
        days = 100
        base_price = 50000
        
        prices = [base_price]
        for i in range(days * 24 - 1):  # 小时数据
            # 市场特征
            trend = 0.0001  # 轻微上涨趋势
            volatility = np.random.normal(0, 0.008)  # 0.8%波动
            mean_reversion = (base_price - prices[-1]) * 0.001  # 均值回归
            
            change = trend + volatility + mean_reversion
            new_price = prices[-1] * (1 + change)
            
            # 防止极端值
            if new_price < base_price * 0.5 or new_price > base_price * 2:
                new_price = prices[-1] * (1 + np.random.normal(0, 0.002))
                
            prices.append(new_price)
        
        return prices
    
    def run_fast_test(self, strategy, lookback=20, threshold=0.5):
        """快速测试参数组合"""
        data = self.get_local_data()
        if len(data) < 100:
            print("❌ 数据不足")
            return None
        
        print(f"🔧 测试参数: lookback={lookback}, threshold={threshold}")
        print(f"📊 数据量: {len(data)} 个价格点")
        
        # 简化的回测逻辑
        balance = 10000
        position = 0
        trades = []
        
        for i in range(lookback, len(data)):
            current_price = data[i]
            historical = data[i-lookback:i]
            
            # 简单的策略逻辑
            avg_price = np.mean(historical)
            price_ratio = current_price / avg_price
            
            # 交易信号
            if price_ratio > (1 + threshold/100) and position == 0:
                # 买入
                position = balance * 0.005 / current_price  # 0.5%仓位
                balance -= balance * 0.005
                trades.append(('BUY', current_price))
                
            elif position > 0 and current_price < avg_price * 0.99:  # 1%止损
                # 卖出
                balance += position * current_price
                trades.append(('SELL', current_price))
                position = 0
        
        # 计算最终权益
        final_equity = balance + (position * data[-1] if position > 0 else 0)
        return_pct = (final_equity - 10000) / 10000 * 100
        
        return {
            'lookback': lookback,
            'threshold': threshold,
            'return': return_pct,
            'trades': len(trades),
            'final_balance': final_equity
        }
    
    def optimize_locally(self):
        """本地优化"""
        print("🚀 启动本地参数优化")
        print("=" * 50)
        
        # 测试不同的参数组合
        param_combinations = [
            (15, 0.3), (20, 0.4), (25, 0.5), 
            (30, 0.6), (35, 0.7), (18, 0.45)
        ]
        
        for lookback, threshold in param_combinations:
            result = self.run_fast_test(None, lookback, threshold)
            if result:
                self.results.append(result)
                print(f"✅ Lookback: {lookback}, Threshold: {threshold}, Return: {result['return']:.2f}%")
        
        # 显示结果
        self.show_results()
    
    def show_results(self):
        """显示优化结果"""
        if not self.results:
            print("❌ 没有优化结果")
            return
        
        sorted_results = sorted(self.results, key=lambda x: x['return'], reverse=True)
        
        print("\n🏆 本地优化结果")
        print("=" * 60)
        for i, result in enumerate(sorted_results):
            print(f"{i+1}. Lookback: {result['lookback']}, Threshold: {result['threshold']:.2f}")
            print(f"   收益率: {result['return']:.2f}% | 交易次数: {result['trades']}")
            print(f"   最终资金: ${result['final_balance']:.2f}")
            print("-" * 60)
        
        best = sorted_results[0]
        print(f"🎯 推荐参数: Lookback={best['lookback']}, Threshold={best['threshold']:.2f}")

if __name__ == "__main__":
    optimizer = LocalOptimizer()
    optimizer.optimize_locally()
    
    print("\n💡 下一步建议:")
    print("1. 修复网络连接后获取真实交易所数据")
    print("2. 使用推荐参数进行详细回测")
    print("3. 验证策略逻辑的正确性")
