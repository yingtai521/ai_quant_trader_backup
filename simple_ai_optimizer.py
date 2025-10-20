import json
import numpy as np
import os
from datetime import datetime

print("🤖 简化版AI优化系统")
print("=" * 50)

class SimpleAIOptimizer:
    def __init__(self):
        self.results = []
    
    def load_data(self):
        """加载所有数据文件"""
        print("📁 加载数据文件...")
        
        data_files = []
        if os.path.exists('real_market_data'):
            data_files = [os.path.join('real_market_data', f) for f in os.listdir('real_market_data') if f.endswith('.json')]
        
        # 也包含根目录的数据文件
        root_files = [f for f in os.listdir() if f.endswith('.json') and 'data' in f.lower()]
        data_files.extend(root_files)
        
        all_prices = []
        
        for file in data_files:
            try:
                with open(file, 'r') as f:
                    data = json.load(f)
                
                if 'data' in data:
                    prices = [item['close'] for item in data['data']]
                    all_prices.extend(prices)
                    print(f"  ✅ {file}: {len(prices)} 个价格点")
                elif 'collected_data' in data:
                    prices = [item['close'] for item in data['collected_data']]
                    all_prices.extend(prices)
                    print(f"  ✅ {file}: {len(prices)} 个价格点")
                    
            except Exception as e:
                print(f"  ❌ {file}: 加载失败 - {e}")
        
        if not all_prices:
            print("❌ 没有找到数据，生成测试数据...")
            all_prices = self.generate_test_data(1000)
        
        print(f"📊 总数据点: {len(all_prices)}")
        return all_prices
    
    def generate_test_data(self, points=1000):
        """生成测试数据"""
        print(f"🎲 生成 {points} 个测试数据点...")
        
        prices = []
        current_price = 50000
        
        for i in range(points):
            # 真实市场波动
            change = np.random.normal(0, 100) + np.sin(i/50)*50
            current_price += change
            current_price = max(current_price, 10000)
            prices.append(current_price)
        
        return prices
    
    def smart_backtest(self, prices, params):
        """智能回测函数"""
        lookback = params['lookback']
        entry_thresh = params['entry_thresh']
        exit_thresh = params['exit_thresh']
        stop_loss = params['stop_loss']
        take_profit = params['take_profit']
        
        if len(prices) < lookback + 10:
            return None
        
        cash = 10000
        position = 0
        trades = 0
        wins = 0
        entry_price = 0
        
        for i in range(lookback, len(prices)):
            current_price = prices[i]
            window = prices[i-lookback:i]
            
            # 技术指标
            mean_price = np.mean(window)
            std_price = np.std(window)
            
            if std_price > 0:
                z_score = (current_price - mean_price) / std_price
            else:
                z_score = 0
            
            current_value = cash + (position * current_price if position > 0 else 0)
            
            # 交易逻辑
            if position == 0:
                # 买入条件
                if z_score < -entry_thresh:
                    position = (cash * 0.5) / current_price
                    cash -= position * current_price
                    entry_price = current_price
                    trades += 1
            else:
                profit_pct = (current_price - entry_price) / entry_price
                
                # 卖出条件
                if (profit_pct > take_profit or 
                    profit_pct < -stop_loss or 
                    z_score > exit_thresh):
                    
                    cash += position * current_price
                    if profit_pct > 0:
                        wins += 1
                    position = 0
                    trades += 1
        
        # 最终结算
        final_balance = cash + (position * prices[-1] if position > 0 else 0)
        total_return = (final_balance - 10000) / 10000 * 100
        
        # 年化计算
        if len(prices) > 252:
            years = len(prices) / 252
            annual_return = ((final_balance / 10000) ** (1/years) - 1) * 100
        else:
            annual_return = total_return
        
        win_rate = (wins / trades * 100) if trades > 0 else 0
        
        return {
            'annual_return': annual_return,
            'total_trades': trades,
            'win_rate': win_rate,
            'final_balance': final_balance,
            'parameters': params
        }
    
    def optimize_parameters(self, num_tests=500):
        """参数优化"""
        print(f"�� 开始参数优化 ({num_tests} 种组合)...")
        
        prices = self.load_data()
        best_result = None
        
        for i in range(num_tests):
            # 随机参数
            params = {
                'lookback': np.random.randint(5, 35),
                'entry_thresh': np.random.uniform(0.005, 0.03),
                'exit_thresh': np.random.uniform(0.005, 0.03),
                'stop_loss': np.random.uniform(0.005, 0.02),
                'take_profit': np.random.uniform(0.01, 0.04)
            }
            
            result = self.smart_backtest(prices, params)
            
            if result and result['total_trades'] > 5:
                self.results.append(result)
                
                if best_result is None or result['annual_return'] > best_result['annual_return']:
                    best_result = result
            
            if (i + 1) % 50 == 0:
                current_best = best_result['annual_return'] if best_result else 0
                print(f"  进度: {i+1}/{num_tests}, 当前最佳: {current_best:.2f}%")
        
        return best_result
    
    def ai_recommendation(self):
        """AI参数推荐"""
        if len(self.results) < 20:
            return None
        
        print("\n🤖 AI参数分析...")
        
        # 简单机器学习 - 找到最佳参数模式
        best_results = sorted(self.results, key=lambda x: x['annual_return'], reverse=True)[:50]
        
        # 分析最佳参数的统计特征
        lookbacks = [r['parameters']['lookback'] for r in best_results]
        entry_threshs = [r['parameters']['entry_thresh'] for r in best_results]
        exit_threshs = [r['parameters']['exit_thresh'] for r in best_results]
        stop_losses = [r['parameters']['stop_loss'] for r in best_results]
        take_profits = [r['parameters']['take_profit'] for r in best_results]
        
        recommended_params = {
            'lookback': int(np.median(lookbacks)),
            'entry_thresh': np.median(entry_threshs),
            'exit_thresh': np.median(exit_threshs),
            'stop_loss': np.median(stop_losses),
            'take_profit': np.median(take_profits)
        }
        
        print("🎯 AI推荐参数:")
        print(f"   回顾期: {recommended_params['lookback']}")
        print(f"   入场阈值: {recommended_params['entry_thresh']:.3f}")
        print(f"   出场阈值: {recommended_params['exit_thresh']:.3f}")
        print(f"   止损: {recommended_params['stop_loss']:.1%}")
        print(f"   止盈: {recommended_params['take_profit']:.1%}")
        
        return recommended_params
    
    def generate_report(self, best_result):
        """生成报告"""
        if not best_result:
            print("❌ 没有有效结果")
            return
        
        print(f"\n📊 优化报告")
        print("=" * 50)
        
        print(f"🎯 最佳表现:")
        print(f"   年化收益率: {best_result['annual_return']:.2f}%")
        print(f"   交易次数: {best_result['total_trades']}")
        print(f"   胜率: {best_result['win_rate']:.1f}%")
        print(f"   最终资金: ${best_result['final_balance']:,.2f}")
        
        params = best_result['parameters']
        print(f"🔧 最佳参数:")
        print(f"   回顾期: {params['lookback']}")
        print(f"   入场阈值: {params['entry_thresh']:.3f}")
        print(f"   出场阈值: {params['exit_thresh']:.3f}")
        print(f"   止损: {params['stop_loss']:.1%}")
        print(f"   止盈: {params['take_profit']:.1%}")
        
        # AI推荐
        ai_params = self.ai_recommendation()
        
        # 保存结果
        output = {
            "timestamp": datetime.now().isoformat(),
            "total_tests": len(self.results),
            "best_result": best_result,
            "ai_recommendation": ai_params,
            "all_results": self.results[:100]  # 保存前100个结果
        }
        
        with open('simple_optimization_results.json', 'w') as f:
            json.dump(output, f, indent=2)
        
        print(f"\n💾 结果已保存: simple_optimization_results.json")
        
        # 月度目标分析
        monthly_return = best_result['annual_return'] / 12
        target_monthly = 10  # 10%月目标
        
        print(f"\n🎯 月度目标分析:")
        print(f"   当前月化收益: {monthly_return:.2f}%")
        print(f"   目标月化收益: {target_monthly:.2f}%")
        
        if monthly_return >= target_monthly:
            print("   ✅ 已达到月收益10%目标!")
        else:
            improvement = target_monthly - monthly_return
            print(f"   🔄 需要提升: {improvement:.2f}%")

def main():
    optimizer = SimpleAIOptimizer()
    
    # 运行优化
    best_result = optimizer.optimize_parameters(500)
    
    if best_result:
        optimizer.generate_report(best_result)
        print(f"\n✅ 优化完成!")
        print("🚀 下一步: 使用最佳参数进行实盘测试准备")
    else:
        print("\n❌ 优化失败")

if __name__ == "__main__":
    main()
