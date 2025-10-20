import json
import numpy as np
from datetime import datetime, timedelta

print("🎯 独立优化器 - 无需导入其他模块")
print("=" * 50)

class StandaloneOptimizer:
    def __init__(self):
        self.results = []
    
    def load_data(self):
        """加载数据 - 独立版本"""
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
                elif isinstance(data, list):
                    for item in data:
                        if 'close' in item:
                            all_prices.append(float(item['close']))
                    print(f"  ✅ {file}: {len(data)} 个数据点")
                    
            except Exception as e:
                print(f"  ❌ {file}: 加载失败 - {e}")
        
        # 如果没有数据，生成测试数据
        if not all_prices:
            print("  🔄 生成测试数据...")
            all_prices = self.generate_test_data()
        
        print(f"📊 总数据点: {len(all_prices)}")
        return all_prices
    
    def generate_test_data(self):
        """生成测试数据"""
        prices = []
        current_price = 50000
        
        for i in range(1000):
            # 随机价格波动
            change = np.random.normal(0, 100)
            current_price += change
            current_price = max(current_price, 1000)  # 防止价格归零
            prices.append(current_price)
        
        # 保存测试数据
        test_data = []
        current_time = datetime.now() - timedelta(days=7)
        
        for price in prices:
            test_data.append({
                'timestamp': current_time.isoformat(),
                'open': price,
                'high': price * 1.002,
                'low': price * 0.998,
                'close': price,
                'volume': np.random.uniform(10, 1000)
            })
            current_time += timedelta(minutes=1)
        
        output = {
            "metadata": {
                "total_data_points": len(test_data),
                "collection_time": datetime.now().isoformat(),
                "symbol": "BTCUSDT",
                "interval": "1m"
            },
            "collected_data": test_data
        }
        
        with open('standalone_test_data.json', 'w') as f:
            json.dump(output, f, indent=2)
        
        print(f"  ✅ 生成 {len(prices)} 个测试数据点")
        return prices
    
    def simple_backtest(self, prices, lookback=20, threshold=0.5, initial_capital=10000):
        """简单回测函数"""
        if len(prices) < lookback:
            return None
        
        cash = initial_capital
        position = 0
        trades = 0
        winning_trades = 0
        total_return = 0
        
        for i in range(lookback, len(prices)):
            current_price = prices[i]
            lookback_prices = prices[i-lookback:i]
            
            # 计算简单指标
            avg_price = np.mean(lookback_prices)
            price_ratio = current_price / avg_price
            
            # 交易逻辑
            if position == 0 and price_ratio > (1 + threshold):
                # 买入
                position = cash / current_price
                cash = 0
                entry_price = current_price
                trades += 1
                
            elif position > 0 and price_ratio < (1 - threshold):
                # 卖出
                cash = position * current_price
                if current_price > entry_price:
                    winning_trades += 1
                position = 0
                trades += 1
        
        # 计算最终资金
        final_balance = cash + (position * prices[-1] if position > 0 else 0)
        total_return = (final_balance - initial_capital) / initial_capital * 100
        
        # 计算胜率
        win_rate = (winning_trades / trades * 100) if trades > 0 else 0
        
        return {
            'total_return': total_return,
            'total_trades': trades,
            'win_rate': win_rate,
            'final_balance': final_balance
        }
    
    def optimize_parameters(self):
        """参数优化"""
        print("\\n🔧 开始参数优化...")
        prices = self.load_data()
        
        if not prices:
            print("❌ 没有可用的数据")
            return None
        
        # 参数组合
        param_combinations = [
            (10, 0.30), (15, 0.40), (20, 0.50),
            (25, 0.60), (30, 0.70), (12, 0.45),
            (18, 0.55), (22, 0.65), (28, 0.35)
        ]
        
        print(f"📊 测试 {len(param_combinations)} 种参数组合...")
        
        for i, (lookback, threshold) in enumerate(param_combinations, 1):
            print(f"  测试 {i}/{len(param_combinations)}: lookback={lookback}, threshold={threshold:.2f}")
            
            result = self.simple_backtest(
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
                    'final_balance': result['final_balance']
                })
        
        return self.show_results()
    
    def show_results(self):
        """显示结果"""
        if not self.results:
            print("❌ 没有优化结果")
            return None
        
        # 排序结果
        sorted_results = sorted(self.results, key=lambda x: x['total_return'], reverse=True)
        
        print("\\n🏆 优化结果排行榜")
        print("=" * 70)
        
        for i, result in enumerate(sorted_results, 1):
            emoji = "💰" if i == 1 else "🔹"
            print(f"{i}. {emoji} Lookback: {result['lookback']}, Threshold: {result['threshold']:.2f}")
            print(f"   收益率: {result['total_return']:7.2f}% | 胜率: {result['win_rate']:5.1f}% | 交易: {result['total_trades']:3}次")
            print(f"   最终资金: ${result['final_balance']:,.2f}")
            print("-" * 70)
        
        # 保存结果
        best = sorted_results[0]
        output = {
            "optimization_time": datetime.now().isoformat(),
            "best_parameters": best,
            "all_results": sorted_results
        }
        
        with open('standalone_optimization_results.json', 'w') as f:
            json.dump(output, f, indent=2)
        
        print(f"\\n🎯 最佳参数: Lookback={best['lookback']}, Threshold={best['threshold']:.2f}")
        print(f"📈 最佳收益率: {best['total_return']:.2f}%")
        print("💾 结果已保存到: standalone_optimization_results.json")
        
        return best

if __name__ == "__main__":
    optimizer = StandaloneOptimizer()
    best_params = optimizer.optimize_parameters()
    
    if best_params:
        print(f"\\n✅ 优化完成!")
        print(f"💡 最佳参数: {best_params}")
        print("\\n🚀 下一步:")
        print("   1. 使用最佳参数进行详细回测")
        print("   2. 进行前向验证")
        print("   3. 开始模拟交易")
    else:
        print("\\n❌ 优化失败")
