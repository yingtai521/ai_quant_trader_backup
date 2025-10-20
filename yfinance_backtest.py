import json
import numpy as np
import pandas as pd
from datetime import datetime

print("🎯 开始 yfinance 数据回测")
print("=" * 60)

# 导入修复后的策略
import completely_fixed_strategy_corrected as strategy

class YFinanceBacktester:
    def __init__(self):
        self.results = []
        
    def load_data(self, filename='crypto_data_yfinance.json'):
        """加载收集的数据"""
        try:
            with open(filename, 'r') as f:
                data = json.load(f)
            print(f"✅ 成功加载数据: {len(data)} 个交易对")
            return data
        except FileNotFoundError:
            print("❌ 数据文件不存在，请先运行数据收集")
            return None
    
    def run_comprehensive_backtest(self, data):
        """运行全面的回测"""
        print("\n📈 开始全面回测...")
        
        all_results = []
        
        for symbol, timeframes in data.items():
            print(f"\n🔍 测试 {symbol}:")
            
            for tf, prices in timeframes.items():
                if len(prices) < 100:  # 需要足够的数据
                    continue
                
                print(f"  📊 {tf} timeframe (数据点: {len(prices)})...")
                
                # 运行策略
                returns, trades = strategy.run_completely_fixed_strategy(prices, f"{symbol}_{tf}")
                
                # 分析交易
                trade_analysis = self.analyze_trades(trades)
                
                result = {
                    'symbol': symbol,
                    'timeframe': tf,
                    'price_change': (prices[-1] - prices[0]) / prices[0] * 100,
                    'strategy_return': returns,
                    'trade_count': trade_analysis['trade_count'],
                    'win_rate': trade_analysis['win_rate'],
                    'profit_factor': trade_analysis['profit_factor'],
                    'max_drawdown': trade_analysis['max_drawdown'],
                    'avg_win': trade_analysis['avg_win'],
                    'avg_loss': trade_analysis['avg_loss'],
                    'largest_win': trade_analysis['largest_win'],
                    'largest_loss': trade_analysis['largest_loss']
                }
                
                all_results.append(result)
                
                print(f"    价格变化: {result['price_change']:.2f}%")
                print(f"    策略收益: {result['strategy_return']:.2f}%")
                print(f"    交易次数: {result['trade_count']}")
                print(f"    胜率: {result['win_rate']:.1%}")
                print(f"    盈亏比: {result['profit_factor']:.2f}")
        
        return pd.DataFrame(all_results)
    
    def analyze_trades(self, trades):
        """分析交易表现"""
        if not trades:
            return {
                'trade_count': 0,
                'win_rate': 0,
                'profit_factor': 0,
                'max_drawdown': 0,
                'avg_win': 0,
                'avg_loss': 0,
                'largest_win': 0,
                'largest_loss': 0
            }
        
        # 提取盈亏交易
        closing_trades = [t for t in trades if t['action'] in ['STOP_LOSS', 'TAKE_PROFIT', 'SIDEWAY_EXIT']]
        
        if not closing_trades:
            return {
                'trade_count': 0,
                'win_rate': 0,
                'profit_factor': 0,
                'max_drawdown': 0,
                'avg_win': 0,
                'avg_loss': 0,
                'largest_win': 0,
                'largest_loss': 0
            }
        
        profit_trades = [t for t in closing_trades if t.get('profit', 0) > 0]
        loss_trades = [t for t in closing_trades if t.get('profit', 0) < 0]
        
        total_trades = len(closing_trades)
        win_rate = len(profit_trades) / total_trades if total_trades > 0 else 0
        
        total_profit = sum(t.get('profit', 0) for t in profit_trades)
        total_loss = abs(sum(t.get('profit', 0) for t in loss_trades))
        profit_factor = total_profit / total_loss if total_loss > 0 else float('inf')
        
        # 计算回撤
        balances = [10000]  # 初始资金
        for trade in trades:
            if 'balance' in trade:
                balances.append(trade['balance'])
        
        peak = 10000
        max_drawdown = 0
        for balance in balances:
            if balance > peak:
                peak = balance
            drawdown = (peak - balance) / peak
            if drawdown > max_drawdown:
                max_drawdown = drawdown
        
        avg_win = np.mean([t.get('profit', 0) for t in profit_trades]) if profit_trades else 0
        avg_loss = np.mean([t.get('profit', 0) for t in loss_trades]) if loss_trades else 0
        largest_win = max([t.get('profit', 0) for t in profit_trades]) if profit_trades else 0
        largest_loss = min([t.get('profit', 0) for t in loss_trades]) if loss_trades else 0
        
        return {
            'trade_count': total_trades,
            'win_rate': win_rate,
            'profit_factor': profit_factor,
            'max_drawdown': max_drawdown * 100,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'largest_win': largest_win,
            'largest_loss': largest_loss
        }
    
    def generate_detailed_report(self, results_df):
        """生成详细回测报告"""
        print("\n" + "=" * 80)
        print("📊 详细回测报告")
        print("=" * 80)
        
        if results_df.empty:
            print("❌ 没有回测结果")
            return
        
        # 总体统计
        print(f"\n📈 总体表现统计:")
        print(f"   平均策略收益率: {results_df['strategy_return'].mean():.2f}%")
        print(f"   收益率标准差: {results_df['strategy_return'].std():.2f}%")
        print(f"   最佳策略收益率: {results_df['strategy_return'].max():.2f}%")
        print(f"   最差策略收益率: {results_df['strategy_return'].min():.2f}%")
        print(f"   平均胜率: {results_df['win_rate'].mean():.1%}")
        print(f"   平均盈亏比: {results_df['profit_factor'].mean():.2f}")
        print(f"   平均最大回撤: {results_df['max_drawdown'].mean():.2f}%")
        print(f"   总测试案例: {len(results_df)}")
        print(f"   盈利测试比例: {(results_df['strategy_return'] > 0).mean():.1%}")
        
        # 按交易对分析
        print(f"\n🔍 按交易对详细分析:")
        for symbol in results_df['symbol'].unique():
            symbol_data = results_df[results_df['symbol'] == symbol]
            print(f"\n  {symbol}:")
            print(f"    平均收益率: {symbol_data['strategy_return'].mean():.2f}%")
            print(f"    平均胜率: {symbol_data['win_rate'].mean():.1%}")
            print(f"    平均盈亏比: {symbol_data['profit_factor'].mean():.2f}")
            print(f"    测试时间框架: {', '.join(symbol_data['timeframe'].unique())}")
            
            # 显示每个时间框架的表现
            for tf in symbol_data['timeframe'].unique():
                tf_data = symbol_data[symbol_data['timeframe'] == tf]
                if not tf_data.empty:
                    row = tf_data.iloc[0]
                    print(f"      {tf}: 收益{row['strategy_return']:.2f}%, 胜率{row['win_rate']:.1%}, 交易{row['trade_count']}次")
        
        # 按时间框架分析
        print(f"\n⏰ 按时间框架分析:")
        for tf in results_df['timeframe'].unique():
            tf_data = results_df[results_df['timeframe'] == tf]
            print(f"  {tf}: 平均收益{tf_data['strategy_return'].mean():.2f}%, 胜率{tf_data['win_rate'].mean():.1%}")
        
        # 策略核心理念验证
        print(f"\n🎯 策略核心理念验证:")
        avg_win_rate = results_df['win_rate'].mean()
        avg_profit_factor = results_df['profit_factor'].mean()
        
        print(f"   平均胜率: {avg_win_rate:.1%}")
        print(f"   平均盈亏比: {avg_profit_factor:.2f}")
        
        if avg_win_rate < 0.5 and avg_profit_factor > 1.5:
            print(f"   ✅ 策略成功体现了'牺牲胜率换取高盈亏比'的核心理念")
        else:
            print(f"   ⚠️ 策略理念需要进一步优化")
        
        # 检查是否满足目标
        print(f"\n🎯 目标验证:")
        # 粗略估算月化收益（假设3个月数据）
        avg_monthly_return = results_df['strategy_return'].mean() / 3
        avg_drawdown = results_df['max_drawdown'].mean()
        
        print(f"   估算月化收益: {avg_monthly_return:.2f}%")
        print(f"   平均最大回撤: {avg_drawdown:.2f}%")
        
        if avg_monthly_return >= 5 and avg_drawdown < 10:
            print(f"   ✅ 策略表现符合初步目标")
        elif avg_monthly_return >= 2:
            print(f"   ⚠️ 策略有盈利潜力，需要进一步优化")
        else:
            print(f"   ❌ 策略需要重大优化")
        
        # 保存详细结果
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_filename = f'backtest_results_{timestamp}.csv'
        results_df.to_csv(results_filename, index=False)
        print(f"\n💾 详细结果已保存到 {results_filename}")

# 执行回测
print("🚀 启动 yfinance 数据回测系统")

backtester = YFinanceBacktester()

# 加载数据
data = backtester.load_data()
if data is None:
    # 如果没有数据，创建一些测试数据
    print("⚠️ 使用测试数据进行演示")
    import yfinance as yf
    collector = YFinanceDataCollector()
    data = collector.collect_comprehensive_data()

# 运行回测
results_df = backtester.run_comprehensive_backtest(data)

# 生成详细报告
backtester.generate_detailed_report(results_df)

print("\n🎯 回测完成！")
print("🔜 下一步: 分析结果并基于真实数据优化策略")
