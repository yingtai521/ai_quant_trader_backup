import json
import numpy as np
import pandas as pd
from datetime import datetime
import os
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
import warnings
warnings.filterwarnings('ignore')

print("🤖 大规模AI优化系统")
print("=" * 50)

class MassiveAIOptimization:
    def __init__(self):
        self.all_results = []
        self.optimization_history = []
        
    def load_all_data(self):
        """加载所有可用数据"""
        print("📁 加载所有市场数据...")
        
        data_files = []
        if os.path.exists('real_market_data'):
            data_files = [os.path.join('real_market_data', f) for f in os.listdir('real_market_data') if f.endswith('.json')]
        
        # 也包含本地测试数据
        local_files = [f for f in os.listdir() if f.endswith('.json') and 'data' in f.lower()]
        data_files.extend(local_files)
        
        all_prices_data = {}
        
        for file in data_files:
            try:
                with open(file, 'r') as f:
                    data = json.load(f)
                
                if 'data' in data:
                    df = pd.DataFrame(data['data'])
                    prices = df['close'].tolist()
                    symbol = data.get('metadata', {}).get('symbol', 'unknown')
                    timeframe = data.get('metadata', {}).get('timeframe', 'unknown')
                    
                    key = f"{symbol}_{timeframe}"
                    all_prices_data[key] = {
                        'prices': prices,
                        'symbol': symbol,
                        'timeframe': timeframe,
                        'data_points': len(prices),
                        'file': file
                    }
                    
                    print(f"  ✅ {key}: {len(prices)} 个价格点")
                    
            except Exception as e:
                print(f"  ❌ {file}: 加载失败 - {e}")
        
        if not all_prices_data:
            print("❌ 没有找到数据文件，生成大规模测试数据...")
            all_prices_data = self.generate_massive_test_data()
        
        return all_prices_data
    
    def generate_massive_test_data(self):
        """生成大规模测试数据"""
        print("🎲 生成大规模多样化测试数据...")
        
        data_sets = {}
        
        # 生成多种市场条件下的数据
        market_conditions = {
            'bull_market': {'trend': 0.0005, 'volatility': 0.015},
            'bear_market': {'trend': -0.0003, 'volatility': 0.025},
            'sideways_market': {'trend': 0.0001, 'volatility': 0.01},
            'high_volatility': {'trend': 0.0002, 'volatility': 0.04},
            'low_volatility': {'trend': 0.0001, 'volatility': 0.005}
        }
        
        for condition, params in market_conditions.items():
            prices = []
            current_price = 50000
            
            for i in range(1000):
                # 复杂市场模型
                trend = params['trend']
                volatility = params['volatility']
                
                # 随机波动 + 趋势
                random_component = np.random.normal(0, volatility)
                
                # 市场周期
                cycle = np.sin(i / 50) * 0.002
                
                # 跳跃风险 (黑天鹅事件)
                jump_risk = 0
                if np.random.random() < 0.005:  # 0.5%概率发生跳跃
                    jump_risk = np.random.normal(0, 0.05)  # 5%的跳跃
                
                price_change = current_price * (trend + random_component + cycle + jump_risk)
                current_price += price_change
                
                # 价格边界
                current_price = max(current_price, 1000)
                current_price = min(current_price, 500000)
                
                prices.append(current_price)
            
            data_sets[f"BTC_USDT_1d_{condition}"] = {
                'prices': prices,
                'symbol': 'BTC/USDT',
                'timeframe': '1d',
                'data_points': len(prices),
                'file': f'generated_{condition}',
                'market_condition': condition
            }
            
            print(f"  ✅ {condition}: {len(prices)} 个价格点")
        
        return data_sets
    
    def advanced_backtest(self, prices, params, initial_capital=10000):
        """高级回测函数 - 支持复杂策略"""
        lookback = params['lookback']
        entry_threshold = params['entry_threshold']
        exit_threshold = params['exit_threshold']
        stop_loss = params['stop_loss']
        take_profit = params['take_profit']
        position_size = params['position_size']
        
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
        trade_history = []
        
        for i in range(lookback, len(prices)):
            current_price = prices[i]
            lookback_prices = prices[i-lookback:i]
            
            # 多重技术指标
            avg_price = np.mean(lookback_prices)
            std_price = np.std(lookback_prices)
            rsi = self.calculate_rsi(lookback_prices)
            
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
            
            # 复杂交易逻辑
            if position == 0:
                # 多重买入条件
                buy_condition = (
                    z_score < -entry_threshold and  # 价格低于均线
                    rsi < 30 and                   # RSI超卖
                    current_price < avg_price      # 价格在均线下方
                )
                
                if buy_condition:
                    # 动态仓位管理
                    position = (cash * position_size) / current_price
                    cash -= position * current_price
                    entry_price = current_price
                    trades += 1
                    
                    trade_history.append({
                        'type': 'BUY', 
                        'price': current_price,
                        'timestamp': i,
                        'z_score': z_score,
                        'rsi': rsi
                    })
                    
            else:
                current_profit = (current_price - entry_price) / entry_price
                
                # 多重卖出条件
                sell_condition = (
                    current_profit > take_profit or                    # 止盈
                    current_profit < -stop_loss or                    # 止损
                    z_score > exit_threshold or                       # 技术指标卖出
                    rsi > 70 or                                      # RSI超买
                    (current_profit > 0 and z_score > exit_threshold * 0.5)  # 部分止盈
                )
                
                if sell_condition:
                    cash += position * current_price
                    if current_profit > 0:
                        winning_trades += 1
                    position = 0
                    trades += 1
                    
                    trade_history.append({
                        'type': 'SELL', 
                        'price': current_price,
                        'profit': current_profit,
                        'reason': 'TAKE_PROFIT' if current_profit > take_profit else 
                                 'STOP_LOSS' if current_profit < -stop_loss else 'TECHNICAL'
                    })
            
            portfolio_values.append(current_portfolio)
        
        # 计算最终结果
        final_balance = cash + (position * prices[-1] if position > 0 else 0)
        total_return = (final_balance - initial_capital) / initial_capital * 100
        
        # 年化收益率
        if len(prices) > 252:
            years = len(prices) / 252
            annual_return = ((final_balance / initial_capital) ** (1/years) - 1) * 100
        else:
            annual_return = total_return
        
        win_rate = (winning_trades / trades * 100) if trades > 0 else 0
        
        # 风险调整后收益
        sharpe_ratio = self.calculate_sharpe_ratio(portfolio_values)
        
        return {
            'total_return': total_return,
            'annual_return': annual_return,
            'total_trades': trades,
            'winning_trades': winning_trades,
            'win_rate': win_rate,
            'final_balance': final_balance,
            'max_drawdown': max_drawdown * 100,
            'sharpe_ratio': sharpe_ratio,
            'parameters': params,
            'trade_history': trade_history[:5]  # 保留前5个交易记录
        }
    
    def calculate_rsi(self, prices, period=14):
        """计算RSI指标"""
        if len(prices) < period + 1:
            return 50
        
        deltas = np.diff(prices)
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)
        
        avg_gains = np.mean(gains[-period:])
        avg_losses = np.mean(losses[-period:])
        
        if avg_losses == 0:
            return 100
        
        rs = avg_gains / avg_losses
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def calculate_sharpe_ratio(self, portfolio_values):
        """计算夏普比率"""
        returns = []
        for i in range(1, len(portfolio_values)):
            daily_return = (portfolio_values[i] - portfolio_values[i-1]) / portfolio_values[i-1]
            returns.append(daily_return)
        
        if len(returns) == 0 or np.std(returns) == 0:
            return 0
        
        excess_returns = [r - 0.02/252 for r in returns]  # 假设无风险利率2%
        sharpe = np.mean(excess_returns) / np.std(excess_returns) * np.sqrt(252)
        return sharpe
    
    def run_massive_optimization(self, total_tests=1000):
        """运行大规模优化"""
        print(f"🔧 开始大规模参数优化 ({total_tests} 种组合)...")
        
        # 扩展参数范围
        param_combinations = self.generate_parameter_combinations(total_tests)
        
        all_data = self.load_all_data()
        
        best_overall = None
        test_count = 0
        
        for data_key, data_info in all_data.items():
            print(f"\n📊 在 {data_key} 上测试...")
            prices = data_info['prices']
            
            for i, params in enumerate(param_combinations):
                if test_count >= total_tests:
                    break
                
                result = self.advanced_backtest(prices, params)
                
                if result and result['total_trades'] > 5:  # 至少有5次交易
                    result['data_set'] = data_key
                    result['market_condition'] = data_info.get('market_condition', 'unknown')
                    self.all_results.append(result)
                    
                    # 更新最佳结果
                    if (best_overall is None or 
                        result['annual_return'] > best_overall['annual_return']):
                        best_overall = result
                
                test_count += 1
                
                if test_count % 100 == 0:
                    print(f"  已完成 {test_count}/{total_tests} 次测试...")
                    if best_overall:
                        print(f"    当前最佳年化收益: {best_overall['annual_return']:.2f}%")
        
        print(f"✅ 完成 {test_count} 次参数测试")
        return best_overall
    
    def generate_parameter_combinations(self, total_tests):
        """生成参数组合"""
        print("🎲 生成多样化参数组合...")
        
        combinations = []
        
        # 扩展的参数范围
        lookbacks = [5, 8, 10, 12, 15, 18, 20, 25, 30]
        entry_thresholds = [0.005, 0.008, 0.01, 0.012, 0.015, 0.018, 0.02, 0.025]
        exit_thresholds = [0.008, 0.01, 0.012, 0.015, 0.018, 0.02, 0.025, 0.03]
        stop_losses = [0.005, 0.008, 0.01, 0.012, 0.015]
        take_profits = [0.01, 0.015, 0.02, 0.025, 0.03, 0.04]
        position_sizes = [0.3, 0.4, 0.5, 0.6, 0.7]
        
        # 随机采样生成组合
        np.random.seed(42)  # 可重复的结果
        
        for _ in range(total_tests):
            params = {
                'lookback': np.random.choice(lookbacks),
                'entry_threshold': np.random.choice(entry_thresholds),
                'exit_threshold': np.random.choice(exit_thresholds),
                'stop_loss': np.random.choice(stop_losses),
                'take_profit': np.random.choice(take_profits),
                'position_size': np.random.choice(position_sizes)
            }
            combinations.append(params)
        
        return combinations
    
    def ai_parameter_recommendation(self):
        """AI参数推荐"""
        print("\n🤖 AI参数推荐系统...")
        
        if len(self.all_results) < 50:
            print("❌ 结果数据不足进行AI分析")
            return None
        
        # 准备训练数据
        features = []
        targets = []
        
        for result in self.all_results:
            params = result['parameters']
            feature = [
                params['lookback'],
                params['entry_threshold'],
                params['exit_threshold'],
                params['stop_loss'],
                params['take_profit'],
                params['position_size']
            ]
            features.append(feature)
            targets.append(result['annual_return'])
        
        X = np.array(features)
        y = np.array(targets)
        
        # 训练模型
        model = RandomForestRegressor(n_estimators=100, random_state=42)
        model.fit(X, y)
        
        # 生成候选参数
        candidate_params = self.generate_parameter_combinations(500)
        candidate_features = []
        
        for params in candidate_params:
            feature = [
                params['lookback'],
                params['entry_threshold'], 
                params['exit_threshold'],
                params['stop_loss'],
                params['take_profit'],
                params['position_size']
            ]
            candidate_features.append(feature)
        
        # 预测收益
        predictions = model.predict(candidate_features)
        
        # 找到最佳参数
        best_idx = np.argmax(predictions)
        best_params = candidate_params[best_idx]
        
        print(f"🎯 AI推荐的最佳参数:")
        print(f"   回顾期: {best_params['lookback']}")
        print(f"   入场阈值: {best_params['entry_threshold']:.3f}")
        print(f"   出场阈值: {best_params['exit_threshold']:.3f}")
        print(f"   止损: {best_params['stop_loss']:.1%}")
        print(f"   止盈: {best_params['take_profit']:.1%}")
        print(f"   仓位大小: {best_params['position_size']:.0%}")
        print(f"   预测年化收益: {predictions[best_idx]:.2f}%")
        
        return best_params
    
    def analyze_and_report(self):
        """分析和报告"""
        if not self.all_results:
            print("❌ 没有优化结果可分析")
            return
        
        print(f"\n📊 大规模优化分析报告")
        print("=" * 60)
        
        # 过滤有效结果
        valid_results = [r for r in self.all_results if r['total_trades'] > 10]
        
        if not valid_results:
            print("⚠️ 没有足够交易次数的有效结果")
            return
        
        print(f"📈 总体统计:")
        print(f"   总测试数: {len(self.all_results)}")
        print(f"   有效结果: {len(valid_results)}")
        print(f"   数据集合: {len(set(r['data_set'] for r in valid_results))}")
        
        # 按年化收益排序
        sorted_results = sorted(valid_results, key=lambda x: x['annual_return'], reverse=True)
        
        print(f"\n🏆 最佳参数组合排行榜 (前10):")
        print("=" * 80)
        
        for i, result in enumerate(sorted_results[:10], 1):
            params = result['parameters']
            emoji = "💰" if i == 1 else "🔹"
            
            print(f"{i}. {emoji} {result['data_set']}")
            print(f"   参数: Lookback={params['lookback']}, "
                  f"Entry={params['entry_threshold']:.3f}, "
                  f"Exit={params['exit_threshold']:.3f}")
            print(f"   风控: 止损={params['stop_loss']:.1%}, "
                  f"止盈={params['take_profit']:.1%}, "
                  f"仓位={params['position_size']:.0%}")
            print(f"   表现: 年化={result['annual_return']:6.2f}% | "
                  f"回撤={result['max_drawdown']:5.2f}% | "
                  f"夏普={result['sharpe_ratio']:5.2f} | "
                  f"胜率={result['win_rate']:5.1f}%")
            print(f"   交易: {result['total_trades']}次 | "
                  f"市场状态: {result.get('market_condition', 'N/A')}")
            print("-" * 80)
        
        # 保存详细结果
        output = {
            "optimization_time": datetime.now().isoformat(),
            "total_tests": len(self.all_results),
            "valid_results": len(valid_results),
            "best_results": sorted_results[:50],
            "ai_recommendation": self.ai_parameter_recommendation()
        }
        
        with open('massive_optimization_results.json', 'w') as f:
            json.dump(output, f, indent=2)
        
        print(f"💾 详细结果已保存到: massive_optimization_results.json")
        
        # 月度目标分析
        best_annual = sorted_results[0]['annual_return'] if sorted_results else 0
        monthly_target = 10  # 月收益10%
        annual_target = ((1 + monthly_target/100) ** 12 - 1) * 100  # 年化214%
        
        print(f"\n🎯 月度收益目标分析:")
        print(f"   当前最佳年化收益: {best_annual:.2f}%")
        print(f"   目标年化收益: {annual_target:.2f}%")
        print(f"   差距: {annual_target - best_annual:.2f}%")
        
        if best_annual >= annual_target:
            print("   ✅ 已达到月收益10%目标!")
        else:
            print("   🔄 需要继续优化以达到目标")

def main():
    optimizer = MassiveAIOptimization()
    
    # 运行大规模优化
    best_result = optimizer.run_massive_optimization(1000)
    
    if best_result:
        print(f"\n✅ 大规模AI优化完成!")
        print(f"🎯 最佳年化收益: {best_result['annual_return']:.2f}%")
        print(f"📊 最大回撤: {best_result['max_drawdown']:.2f}%")
        
        # 生成详细报告
        optimizer.analyze_and_report()
        
        print(f"\n🚀 下一步:")
        print("   1. 使用AI推荐参数进行验证")
        print("   2. 多市场条件测试")
        print("   3. 准备实盘系统")
    else:
        print("\n❌ 优化失败，请检查数据和参数")

if __name__ == "__main__":
    main()
