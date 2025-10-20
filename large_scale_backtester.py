import json
import pandas as pd
import numpy as np
from datetime import datetime
import os

print("📊 大规模回测优化系统")
print("=" * 50)

class LargeScaleBacktester:
    def __init__(self):
        self.results = []
        self.optimization_history = []
    
    def load_real_data(self, data_file):
        """加载真实数据"""
        print(f"📁 加载数据: {data_file}")
        
        try:
            with open(data_file, 'r') as f:
                data = json.load(f)
            
            if 'data' in data:
                df = pd.DataFrame(data['data'])
                prices = df['close'].tolist()
                print(f"✅ 加载 {len(prices)} 个价格点")
                return prices
            else:
                print("❌ 数据格式不正确")
                return None
                
        except Exception as e:
            print(f"❌ 加载失败: {e}")
            return None
    
    def advanced_backtest(self, prices, params, initial_capital=10000):
        """高级回测函数"""
        lookback = params['lookback']
        threshold = params['threshold']
        stop_loss = params.get('stop_loss', 0.01)  # 1%止损
        take_profit = params.get('take_profit', 0.02)  # 2%止盈
        
        if len(prices) < lookback + 10:
            return None
        
        cash = initial_capital
        position = 0
        trades = 0
        winning_trades = 0
        entry_price = 0
        max_drawdown = 0
        peak_value = initial_capital
        
        portfolio_values = [initial_capital]
        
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
            
            current_portfolio = cash + (position * current_price if position > 0 else 0)
            
            # 计算回撤
            if current_portfolio > peak_value:
                peak_value = current_portfolio
            
            drawdown = (peak_value - current_portfolio) / peak_value
            if drawdown > max_drawdown:
                max_drawdown = drawdown
            
            # 交易逻辑
            if position == 0:
                # 买入条件
                if z_score < -threshold:
                    position = (cash * 0.5) / current_price  # 50%仓位
                    cash -= position * current_price
                    entry_price = current_price
                    trades += 1
                    
            else:
                current_profit = (current_price - entry_price) / entry_price
                
                # 卖出条件
                sell_condition = (
                    current_profit > take_profit or  # 止盈
                    current_profit < -stop_loss or   # 止损
                    z_score > threshold              # 技术指标卖出
                )
                
                if sell_condition:
                    cash += position * current_price
                    if current_profit > 0:
                        winning_trades += 1
                    position = 0
                    trades += 1
            
            portfolio_values.append(current_portfolio)
        
        # 计算最终结果
        final_balance = cash + (position * prices[-1] if position > 0 else 0)
        total_return = (final_balance - initial_capital) / initial_capital * 100
        win_rate = (winning_trades / trades * 100) if trades > 0 else 0
        
        # 计算年化收益率
        if len(prices) > 252:  # 假设1年有252个交易日
            years = len(prices) / 252
            annual_return = ((final_balance / initial_capital) ** (1/years) - 1) * 100
        else:
            annual_return = total_return
        
        return {
            'total_return': total_return,
            'annual_return': annual_return,
            'total_trades': trades,
            'winning_trades': winning_trades,
            'win_rate': win_rate,
            'final_balance': final_balance,
            'max_drawdown': max_drawdown * 100,
            'sharpe_ratio': self.calculate_sharpe_ratio(portfolio_values),
            'parameters': params
        }
    
    def calculate_sharpe_ratio(self, portfolio_values):
        """计算夏普比率"""
        returns = []
        for i in range(1, len(portfolio_values)):
            daily_return = (portfolio_values[i] - portfolio_values[i-1]) / portfolio_values[i-1]
            returns.append(daily_return)
        
        if len(returns) == 0:
            return 0
        
        excess_returns = [r - 0.02/252 for r in returns]  # 假设无风险利率2%
        if np.std(excess_returns) == 0:
            return 0
        
        sharpe = np.mean(excess_returns) / np.std(excess_returns) * np.sqrt(252)
        return sharpe
    
    def optimize_parameters(self, prices, param_ranges):
        """参数优化"""
        print("🔧 开始大规模参数优化...")
        
        best_result = None
        test_count = 0
        
        # 参数网格搜索
        for lookback in param_ranges['lookback']:
            for threshold in param_ranges['threshold']:
                for stop_loss in param_ranges['stop_loss']:
                    for take_profit in param_ranges['take_profit']:
                        
                        params = {
                            'lookback': lookback,
                            'threshold': threshold,
                            'stop_loss': stop_loss,
                            'take_profit': take_profit
                        }
                        
                        result = self.advanced_backtest(prices, params)
                        
                        if result and result['total_trades'] > 10:  # 至少有10次交易
                            self.results.append(result)
                            
                            # 更新最佳结果
                            if best_result is None or result['annual_return'] > best_result['annual_return']:
                                best_result = result
                        
                        test_count += 1
                        if test_count % 100 == 0:
                            print(f"  已完成 {test_count} 次测试...")
        
        print(f"✅ 完成 {test_count} 次参数测试")
        return best_result
    
    def run_comprehensive_backtest(self, data_files, param_ranges):
        """综合回测"""
        print("🎯 开始综合回测分析")
        print("=" * 40)
        
        all_results = []
        
        for data_file in data_files:
            print(f"\n📊 分析数据文件: {data_file}")
            prices = self.load_real_data(data_file)
            
            if prices:
                best_result = self.optimize_parameters(prices, param_ranges)
                
                if best_result:
                    best_result['data_file'] = data_file
                    all_results.append(best_result)
                    
                    print(f"✅ 最佳参数: Lookback={best_result['parameters']['lookback']}, "
                          f"Threshold={best_result['parameters']['threshold']:.3f}")
                    print(f"   年化收益: {best_result['annual_return']:.2f}%, "
                          f"最大回撤: {best_result['max_drawdown']:.2f}%")
        
        # 综合分析
        if all_results:
            self.analyze_results(all_results)
        
        return all_results
    
    def analyze_results(self, results):
        """分析优化结果"""
        print(f"\n📈 综合结果分析")
        print("=" * 50)
        
        # 按年化收益排序
        sorted_results = sorted(results, key=lambda x: x['annual_return'], reverse=True)
        
        print("🏆 最佳参数组合排行榜:")
        for i, result in enumerate(sorted_results[:10], 1):
            params = result['parameters']
            print(f"{i}. Lookback: {params['lookback']:2d}, "
                  f"Threshold: {params['threshold']:.3f}, "
                  f"止损: {params['stop_loss']:.1%}, "
                  f"止盈: {params['take_profit']:.1%}")
            print(f"   年化收益: {result['annual_return']:6.2f}% | "
                  f"最大回撤: {result['max_drawdown']:5.2f}% | "
                  f"夏普比率: {result['sharpe_ratio']:5.2f} | "
                  f"胜率: {result['win_rate']:5.1f}%")
            print(f"   数据文件: {result['data_file']}")
            print("-" * 80)
        
        # 保存详细结果
        output = {
            "analysis_time": datetime.now().isoformat(),
            "total_tests": len(self.results),
            "best_results": sorted_results[:20],
            "all_results": self.results
        }
        
        with open('comprehensive_optimization_results.json', 'w') as f:
            json.dump(output, f, indent=2)
        
        print(f"💾 详细结果已保存到: comprehensive_optimization_results.json")

# 定义参数范围
param_ranges = {
    'lookback': [5, 10, 15, 20, 25, 30],
    'threshold': [0.005, 0.01, 0.015, 0.02, 0.025, 0.03],
    'stop_loss': [0.005, 0.01, 0.015, 0.02],
    'take_profit': [0.01, 0.015, 0.02, 0.025, 0.03]
}

if __name__ == "__main__":
    backtester = LargeScaleBacktester()
    
    # 查找所有数据文件
    data_files = []
    if os.path.exists('real_market_data'):
        data_files = [os.path.join('real_market_data', f) for f in os.listdir('real_market_data') if f.endswith('.json')]
    
    if not data_files:
        print("❌ 没有找到数据文件，请先运行数据收集器")
    else:
        print(f"📁 找到 {len(data_files)} 个数据文件")
        results = backtester.run_comprehensive_backtest(data_files, param_ranges)
        
        if results:
            print(f"\n✅ 大规模回测完成!")
            print(f"📊 共测试 {len(backtester.results)} 种参数组合")
            print(f"🎯 找到 {len(results)} 个有效结果")
        else:
            print("\n❌ 回测失败，请检查数据")
