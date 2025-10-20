import json
import numpy as np
from datetime import datetime, timedelta

print("🎯 改进版优化器 - 修复交易逻辑")
print("=" * 50)

class ImprovedOptimizer:
    def __init__(self):
        self.results = []
    
    def load_data(self):
        """加载数据"""
        print("📁 加载数据文件...")
        data_files = [
            'market_data_20251012_155019.json',
            'market_data_20251012_155338.json', 
            'simple_test_data.json'
        ]
        
        all_prices = []
        
        for file in data_files:
            try:
                with open(file, 'r') as f:
                    data = json.load(f)
                
                if isinstance(data, dict) and 'collected_data' in data:
                    for item in data['collected_data']:
                        if 'close' in item:
                            all_prices.append(float(item['close']))
                    print(f"  ✅ {file}: {len(data['collected_data'])} 个数据点")
                    
            except Exception as e:
                print(f"  ❌ {file}: 加载失败 - {e}")
        
        if not all_prices:
            print("  🔄 生成测试数据...")
            all_prices = self.generate_volatile_data()
        
        print(f"📊 总数据点: {len(all_prices)}")
        return all_prices
    
    def generate_volatile_data(self):
        """生成有波动性的测试数据"""
        print("  🎲 生成有波动性的测试数据...")
        prices = []
        current_price = 50000
        
        # 生成有趋势和波动的数据
        for i in range(2000):
            # 趋势 + 随机波动
            trend = np.sin(i / 50) * 1000  # 周期性趋势
            noise = np.random.normal(0, 200)  # 随机噪声
            current_price += trend * 0.1 + noise
            
            # 确保价格合理
            current_price = max(current_price, 10000)
            current_price = min(current_price, 100000)
            
            prices.append(current_price)
        
        # 保存数据
        test_data = []
        current_time = datetime.now() - timedelta(days=14)
        
        for price in prices:
            test_data.append({
                'timestamp': current_time.isoformat(),
                'open': price,
                'high': price * (1 + np.random.random() * 0.01),
                'low': price * (1 - np.random.random() * 0.01),
                'close': price,
                'volume': np.random.uniform(100, 1000)
            })
            current_time += timedelta(minutes=5)
        
        output = {
            "metadata": {
                "total_data_points": len(test_data),
                "collection_time": datetime.now().isoformat(),
                "symbol": "BTCUSDT",
                "interval": "5m",
                "volatility": "high"
            },
            "collected_data": test_data
        }
        
        with open('volatile_test_data.json', 'w') as f:
            json.dump(output, f, indent=2)
        
        print(f"  ✅ 生成 {len(prices)} 个有波动性的数据点")
        return prices
    
    def improved_backtest(self, prices, lookback=20, threshold=0.02, initial_capital=10000):
        """改进的回测函数 - 使用更敏感的交易逻辑"""
        if len(prices) < lookback + 10:
            return None
        
        cash = initial_capital
        position = 0
        trades = 0
        winning_trades = 0
        entry_price = 0
        
        # 交易记录
        trade_history = []
        
        for i in range(lookback, len(prices)):
            current_price = prices[i]
            lookback_prices = prices[i-lookback:i]
            
            # 计算技术指标
            avg_price = np.mean(lookback_prices)
            std_price = np.std(lookback_prices)
            
            # 标准化价格偏离
            if std_price > 0:
                z_score = (current_price - avg_price) / std_price
            else:
                z_score = 0
            
            # 改进的交易逻辑
            if position == 0:
                # 没有仓位时，寻找买入机会
                if z_score < -threshold:  # 价格低于均线，买入
                    # 买入
                    position = (cash * 0.5) / current_price  # 使用50%资金
                    cash -= position * current_price
                    entry_price = current_price
                    trades += 1
                    trade_history.append({
                        'type': 'BUY', 'price': current_price, 
                        'time': i, 'reason': f'z_score: {z_score:.3f}'
                    })
                    
            else:
                # 有仓位时，寻找卖出机会
                profit_ratio = (current_price - entry_price) / entry_price
                
                # 止盈止损逻辑
                if profit_ratio > threshold * 2:  # 止盈
                    cash += position * current_price
                    if profit_ratio > 0:
                        winning_trades += 1
                    position = 0
                    trades += 1
                    trade_history.append({
                        'type': 'SELL', 'price': current_price,
                        'profit': profit_ratio, 'reason': 'TAKE_PROFIT'
                    })
                    
                elif profit_ratio < -threshold:  # 止损
                    cash += position * current_price
                    position = 0
                    trades += 1
                    trade_history.append({
                        'type': 'SELL', 'price': current_price,
                        'profit': profit_ratio, 'reason': 'STOP_LOSS'
                    })
                
                elif z_score > threshold:  # 价格高于均线，卖出
                    cash += position * current_price
                    profit_ratio = (current_price - entry_price) / entry_price
                    if profit_ratio > 0:
                        winning_trades += 1
                    position = 0
                    trades += 1
                    trade_history.append({
                        'type': 'SELL', 'price': current_price,
                        'profit': profit_ratio, 'reason': f'z_score: {z_score:.3f}'
                    })
        
        # 计算最终资金
        final_balance = cash + (position * prices[-1] if position > 0 else 0)
        total_return = (final_balance - initial_capital) / initial_capital * 100
        
        # 计算胜率
        win_rate = (winning_trades / trades * 100) if trades > 0 else 0
        
        return {
            'total_return': total_return,
            'total_trades': trades,
            'win_rate': win_rate,
            'final_balance': final_balance,
            'trade_history': trade_history[:10]  # 只保留前10个交易记录
        }
    
    def optimize_parameters(self):
        """参数优化"""
        print("\\n🔧 开始参数优化...")
        prices = self.load_data()
        
        if not prices:
            print("❌ 没有可用的数据")
            return None
        
        # 使用更合理的参数范围
        param_combinations = [
            (10, 0.01), (15, 0.015), (20, 0.02),
            (25, 0.025), (30, 0.03), (12, 0.018),
            (18, 0.022), (22, 0.028), (28, 0.012)
        ]
        
        print(f"📊 测试 {len(param_combinations)} 种参数组合...")
        
        for i, (lookback, threshold) in enumerate(param_combinations, 1):
            print(f"  测试 {i}/{len(param_combinations)}: lookback={lookback}, threshold={threshold:.3f}")
            
            result = self.improved_backtest(
                prices=prices,
                lookback=lookback,
                threshold=threshold
            )
            
            if result:
                self.results.append({
                    'lookback': lookback,
                    'threshold': threshold,
                    'total_return': result['total_return'],
                    'total_trades': result['total_trades'],
                    'win_rate': result['win_rate'],
                    'final_balance': result['final_balance'],
                    'sample_trades': result.get('trade_history', [])
                })
                
                print(f"   结果: 收益率={result['total_return']:.2f}%, 交易={result['total_trades']}次")
            else:
                print(f"   结果: 无交易")
        
        return self.show_results()
    
    def show_results(self):
        """显示结果"""
        if not self.results:
            print("❌ 没有优化结果")
            return None
        
        # 过滤有交易的结果
        valid_results = [r for r in self.results if r['total_trades'] > 0]
        
        if not valid_results:
            print("⚠️ 所有参数组合都没有产生交易")
            print("💡 建议: 降低阈值或增加数据波动性")
            return None
        
        # 按收益率排序
        sorted_results = sorted(valid_results, key=lambda x: x['total_return'], reverse=True)
        
        print("\\n🏆 优化结果排行榜")
        print("=" * 70)
        
        for i, result in enumerate(sorted_results, 1):
            emoji = "💰" if i == 1 else "🔹"
            print(f"{i}. {emoji} Lookback: {result['lookback']}, Threshold: {result['threshold']:.3f}")
            print(f"   收益率: {result['total_return']:7.2f}% | 胜率: {result['win_rate']:5.1f}% | 交易: {result['total_trades']:3}次")
            print(f"   最终资金: ${result['final_balance']:,.2f}")
            
            # 显示示例交易
            if result['sample_trades']:
                print(f"   示例交易: {len(result['sample_trades'])} 笔")
            print("-" * 70)
        
        # 保存结果
        best = sorted_results[0]
        output = {
            "optimization_time": datetime.now().isoformat(),
            "data_points_used": len(self.load_data()),
            "best_parameters": best,
            "all_results": sorted_results,
            "strategy": "improved_mean_reversion"
        }
        
        with open('improved_optimization_results.json', 'w') as f:
            json.dump(output, f, indent=2)
        
        print(f"\\n🎯 最佳参数: Lookback={best['lookback']}, Threshold={best['threshold']:.3f}")
        print(f"📈 最佳收益率: {best['total_return']:.2f}%")
        print(f"💪 交易次数: {best['total_trades']}次")
        print("💾 结果已保存到: improved_optimization_results.json")
        
        return best

if __name__ == "__main__":
    optimizer = ImprovedOptimizer()
    best_params = optimizer.optimize_parameters()
    
    if best_params:
        print(f"\\n✅ 优化完成!")
        print(f"💡 最佳参数: {best_params}")
        print("\\n🚀 下一步:")
        print("   1. 使用最佳参数进行详细回测")
        print("   2. 进行前向验证")
        print("   3. 开始模拟交易")
    else:
        print("\\n❌ 优化失败，建议检查数据波动性和交易逻辑")
