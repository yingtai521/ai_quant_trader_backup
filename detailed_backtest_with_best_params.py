import json
import numpy as np
from datetime import datetime, timedelta

print("🎯 详细回测 - 使用最佳参数")
print("=" * 50)

class DetailedBacktest:
    def __init__(self):
        self.trade_history = []
        self.portfolio_values = []
        
    def load_data(self):
        """加载数据"""
        print("📁 加载数据...")
        try:
            with open('simple_test_data.json', 'r') as f:
                data = json.load(f)
            prices = [item['close'] for item in data['collected_data']]
            print(f"✅ 加载 {len(prices)} 个价格点")
            return prices
        except:
            print("❌ 数据加载失败，生成测试数据")
            return self.generate_test_data()
    
    def generate_test_data(self):
        """生成测试数据"""
        prices = []
        current_price = 50000
        
        for i in range(1000):
            change = np.random.normal(0, 100)
            current_price += change
            current_price = max(current_price, 10000)
            prices.append(current_price)
        
        return prices
    
    def run_detailed_backtest(self, prices, lookback=12, threshold=0.018, initial_capital=10000):
        """运行详细回测"""
        print(f"\\n🔧 开始详细回测")
        print(f"   参数: lookback={lookback}, threshold={threshold:.3f}")
        print(f"   初始资金: ${initial_capital:,.2f}")
        
        cash = initial_capital
        position = 0
        total_trades = 0
        winning_trades = 0
        entry_price = 0
        
        # 记录组合价值
        self.portfolio_values = [initial_capital]
        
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
            
            # 交易逻辑
            trade_executed = False
            
            if position == 0:
                # 没有仓位时，寻找买入机会
                if z_score < -threshold:  # 价格低于均线，买入
                    position = (cash * 0.5) / current_price  # 使用50%资金
                    cash -= position * current_price
                    entry_price = current_price
                    total_trades += 1
                    
                    self.trade_history.append({
                        'type': 'BUY', 
                        'price': current_price,
                        'timestamp': i,
                        'z_score': z_score,
                        'portfolio_value': cash + position * current_price
                    })
                    trade_executed = True
                    
            else:
                # 有仓位时，寻找卖出机会
                profit_ratio = (current_price - entry_price) / entry_price
                
                # 止盈止损逻辑
                if profit_ratio > threshold * 2:  # 止盈
                    cash += position * current_price
                    if profit_ratio > 0:
                        winning_trades += 1
                    position = 0
                    total_trades += 1
                    
                    self.trade_history.append({
                        'type': 'SELL', 
                        'price': current_price,
                        'profit': profit_ratio,
                        'reason': 'TAKE_PROFIT',
                        'portfolio_value': cash
                    })
                    trade_executed = True
                    
                elif profit_ratio < -threshold:  # 止损
                    cash += position * current_price
                    position = 0
                    total_trades += 1
                    
                    self.trade_history.append({
                        'type': 'SELL', 
                        'price': current_price,
                        'profit': profit_ratio,
                        'reason': 'STOP_LOSS', 
                        'portfolio_value': cash
                    })
                    trade_executed = True
                
                elif z_score > threshold:  # 价格高于均线，卖出
                    cash += position * current_price
                    profit_ratio = (current_price - entry_price) / entry_price
                    if profit_ratio > 0:
                        winning_trades += 1
                    position = 0
                    total_trades += 1
                    
                    self.trade_history.append({
                        'type': 'SELL',
                        'price': current_price,
                        'profit': profit_ratio,
                        'reason': f'z_score: {z_score:.3f}',
                        'portfolio_value': cash
                    })
                    trade_executed = True
            
            # 记录组合价值
            current_portfolio_value = cash + (position * current_price if position > 0 else 0)
            self.portfolio_values.append(current_portfolio_value)
        
        # 计算最终结果
        final_balance = cash + (position * prices[-1] if position > 0 else 0)
        total_return = (final_balance - initial_capital) / initial_capital * 100
        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
        
        return {
            'total_return': total_return,
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'win_rate': win_rate,
            'final_balance': final_balance,
            'max_portfolio_value': max(self.portfolio_values),
            'min_portfolio_value': min(self.portfolio_values),
            'trade_history': self.trade_history
        }
    
    def generate_report(self, result):
        """生成详细报告"""
        print("\\n📊 详细回测报告")
        print("=" * 60)
        
        print(f"🎯 策略表现概览:")
        print(f"   最终资金: ${result['final_balance']:,.2f}")
        print(f"   总收益率: {result['total_return']:.2f}%")
        print(f"   交易次数: {result['total_trades']} 次")
        print(f"   盈利交易: {result['winning_trades']} 次")
        print(f"   胜率: {result['win_rate']:.1f}%")
        print(f"   最大组合价值: ${result['max_portfolio_value']:,.2f}")
        print(f"   最小组合价值: ${result['min_portfolio_value']:,.2f}")
        
        # 计算最大回撤
        max_drawdown = self.calculate_max_drawdown()
        print(f"   最大回撤: {max_drawdown:.2f}%")
        
        # 交易统计
        print(f"\\n�� 交易统计:")
        buy_trades = [t for t in result['trade_history'] if t['type'] == 'BUY']
        sell_trades = [t for t in result['trade_history'] if t['type'] == 'SELL']
        
        print(f"   买入交易: {len(buy_trades)} 次")
        print(f"   卖出交易: {len(sell_trades)} 次")
        
        # 盈利分析
        profitable_trades = [t for t in sell_trades if t.get('profit', 0) > 0]
        loss_trades = [t for t in sell_trades if t.get('profit', 0) <= 0]
        
        if profitable_trades:
            avg_profit = np.mean([t['profit'] for t in profitable_trades]) * 100
            max_profit = max([t['profit'] for t in profitable_trades]) * 100
            print(f"   平均盈利: {avg_profit:.2f}%")
            print(f"   最大单笔盈利: {max_profit:.2f}%")
        
        if loss_trades:
            avg_loss = np.mean([t['profit'] for t in loss_trades]) * 100
            max_loss = min([t['profit'] for t in loss_trades]) * 100
            print(f"   平均亏损: {avg_loss:.2f}%")
            print(f"   最大单笔亏损: {max_loss:.2f}%")
        
        # 显示最近交易
        print(f"\\n🔄 最近10笔交易:")
        recent_trades = result['trade_history'][-10:] if len(result['trade_history']) > 10 else result['trade_history']
        for trade in recent_trades:
            profit_str = f", 盈亏: {trade.get('profit', 0)*100:.2f}%" if 'profit' in trade else ""
            print(f"   {trade['type']} @ ${trade['price']:.2f}{profit_str}")
    
    def calculate_max_drawdown(self):
        """计算最大回撤"""
        peak = self.portfolio_values[0]
        max_dd = 0
        
        for value in self.portfolio_values:
            if value > peak:
                peak = value
            dd = (peak - value) / peak * 100
            if dd > max_dd:
                max_dd = dd
        
        return max_dd

def main():
    # 从优化结果加载最佳参数
    try:
        with open('improved_optimization_results.json', 'r') as f:
            optimization_data = json.load(f)
        
        best_params = optimization_data['best_parameters']
        lookback = best_params['lookback']
        threshold = best_params['threshold']
        
        print(f"🎯 使用优化得到的最佳参数:")
        print(f"   Lookback: {lookback}")
        print(f"   Threshold: {threshold:.3f}")
        
    except:
        print("⚠️ 无法加载优化结果，使用默认参数")
        lookback = 12
        threshold = 0.018
    
    # 运行详细回测
    backtest = DetailedBacktest()
    prices = backtest.load_data()
    
    result = backtest.run_detailed_backtest(
        prices=prices,
        lookback=lookback,
        threshold=threshold,
        initial_capital=10000
    )
    
    # 生成报告
    backtest.generate_report(result)
    
    # 保存详细结果
    output = {
        "backtest_time": datetime.now().isoformat(),
        "parameters_used": {"lookback": lookback, "threshold": threshold},
        "results": result,
        "portfolio_values": backtest.portfolio_values
    }
    
    with open('detailed_backtest_results.json', 'w') as f:
        json.dump(output, f, indent=2)
    
    print(f"\\n💾 详细回测结果已保存到: detailed_backtest_results.json")
    print(f"\\n🚀 下一步建议:")
    print("   1. 分析回测报告，确认策略稳定性")
    print("   2. 开始前向验证测试")
    print("   3. 准备三阶段实盘测试")

if __name__ == "__main__":
    main()
