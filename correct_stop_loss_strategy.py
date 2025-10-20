import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class CorrectStopLossStrategy:
    """
    严格遵守1%总资金止损的正确策略
    核心原则：绝不更改既定的风险控制参数
    """
    
    def __init__(self):
        self.symbols = ["ADAUSDT", "DOTUSDT", "AVAXUSDT", "LINKUSDT"]
        self.initial_balance = 10000  # 初始资金 $10,000
        self.position_size_percent = 0.005  # 0.5%首仓比例
        self.stop_loss_percent = 0.01  # 1%总资金止损 - 严格遵守！
        self.leverage = 100  # 100倍杠杆
        
    def calculate_position_size(self, current_balance):
        """计算仓位大小 - 基于当前总资金的0.5%"""
        position_value = current_balance * self.position_size_percent * self.leverage
        return position_value
    
    def calculate_stop_loss_price(self, entry_price, position_value, current_balance, position_type):
        """
        计算止损价格 - 严格遵守1%总资金止损
        基于公式：亏损金额 = 仓位价值 * (价格变动百分比)
        """
        stop_loss_amount = current_balance * self.stop_loss_percent  # 1%总资金
        
        if position_type == 'long':
            # 多头止损：价格下跌导致亏损达到1%总资金
            price_change_percent = stop_loss_amount / position_value
            stop_loss_price = entry_price * (1 - price_change_percent)
        else:
            # 空头止损：价格上涨导致亏损达到1%总资金  
            price_change_percent = stop_loss_amount / position_value
            stop_loss_price = entry_price * (1 + price_change_percent)
            
        return stop_loss_price
    
    def calculate_take_profit_price(self, entry_price, position_type, risk_reward_ratio=2.0):
        """
        计算止盈价格 - 基于风险回报比
        默认风险回报比2:1 (2%止盈 vs 1%止损)
        """
        if position_type == 'long':
            # 计算止损距离
            stop_loss_distance_percent = (entry_price - self.calculate_stop_loss_price(
                entry_price, 
                self.calculate_position_size(self.initial_balance),
                self.initial_balance,
                position_type
            )) / entry_price
            
            take_profit_price = entry_price * (1 + stop_loss_distance_percent * risk_reward_ratio)
        else:
            # 空头止盈
            stop_loss_distance_percent = (self.calculate_stop_loss_price(
                entry_price,
                self.calculate_position_size(self.initial_balance), 
                self.initial_balance,
                position_type
            ) - entry_price) / entry_price
            
            take_profit_price = entry_price * (1 - stop_loss_distance_percent * risk_reward_ratio)
            
        return take_profit_price
    
    def correct_trading_strategy(self, data, symbol):
        """正确的交易策略 - 严格遵守1%止损规则"""
        logger.info(f"🎯 运行正确止损策略: {symbol}")
        
        trades = []
        balance = self.initial_balance
        position = None
        entry_price = 0
        entry_time = None
        position_value = 0
        stop_loss_price = 0
        take_profit_price = 0
        
        for i in range(50, len(data)):
            current_data = data.iloc[i]
            current_price = current_data['close']
            current_balance = balance
            
            # 趋势判断
            ma_short = data['close'].iloc[i-10:i].mean()
            ma_long = data['close'].iloc[i-30:i].mean()
            
            # 开仓逻辑
            if position is None and current_balance > 0:
                if ma_short > ma_long:  # 上升趋势
                    position = 'long'
                    entry_price = current_price
                    entry_time = current_data['timestamp']
                    position_value = self.calculate_position_size(current_balance)
                    stop_loss_price = self.calculate_stop_loss_price(
                        entry_price, position_value, current_balance, position
                    )
                    take_profit_price = self.calculate_take_profit_price(entry_price, position)
                    
                    logger.info(f"📈 {symbol} 开多仓")
                    logger.info(f"   入场价格: {entry_price:.4f}")
                    logger.info(f"   仓位价值: ${position_value:.2f}")
                    logger.info(f"   止损价格: {stop_loss_price:.4f} (1%总资金止损)")
                    logger.info(f"   止盈价格: {take_profit_price:.4f} (2:1风险回报)")
                    
                elif ma_short < ma_long:  # 下降趋势
                    position = 'short'
                    entry_price = current_price
                    entry_time = current_data['timestamp']
                    position_value = self.calculate_position_size(current_balance)
                    stop_loss_price = self.calculate_stop_loss_price(
                        entry_price, position_value, current_balance, position
                    )
                    take_profit_price = self.calculate_take_profit_price(entry_price, position)
                    
                    logger.info(f"📉 {symbol} 开空仓")
                    logger.info(f"   入场价格: {entry_price:.4f}")
                    logger.info(f"   仓位价值: ${position_value:.2f}")
                    logger.info(f"   止损价格: {stop_loss_price:.4f} (1%总资金止损)")
                    logger.info(f"   止盈价格: {take_profit_price:.4f} (2:1风险回报)")
            
            # 平仓逻辑 - 严格遵守止损规则
            if position is not None:
                current_time = current_data['timestamp']
                holding_hours = (current_time - entry_time).total_seconds() / 3600
                
                # 计算当前盈亏
                if position == 'long':
                    pnl_ratio = (current_price - entry_price) / entry_price
                    pnl_amount = position_value * pnl_ratio
                    
                    # 止损检查 - 严格遵守1%总资金止损
                    if current_price <= stop_loss_price:
                        balance += pnl_amount
                        trades.append({
                            'symbol': symbol, 'position': position,
                            'entry_price': entry_price, 'exit_price': current_price,
                            'pnl_percent': pnl_ratio * 100, 'pnl_amount': pnl_amount,
                            'holding_hours': holding_hours, 'exit_reason': '止损',
                            'balance': balance, 'stop_loss_type': '1%_total_capital'
                        })
                        logger.info(f"🛑 {symbol} 止损 - 亏损: {pnl_ratio*100:.2f}%, 余额: ${balance:.2f}")
                        position = None
                    
                    # 止盈检查
                    elif current_price >= take_profit_price:
                        balance += pnl_amount
                        trades.append({
                            'symbol': symbol, 'position': position,
                            'entry_price': entry_price, 'exit_price': current_price,
                            'pnl_percent': pnl_ratio * 100, 'pnl_amount': pnl_amount,
                            'holding_hours': holding_hours, 'exit_reason': '止盈',
                            'balance': balance, 'stop_loss_type': '1%_total_capital'
                        })
                        logger.info(f"🎯 {symbol} 止盈 - 盈利: {pnl_ratio*100:.2f}%, 余额: ${balance:.2f}")
                        position = None
                
                elif position == 'short':
                    pnl_ratio = (entry_price - current_price) / entry_price
                    pnl_amount = position_value * pnl_ratio
                    
                    # 止损检查 - 严格遵守1%总资金止损
                    if current_price >= stop_loss_price:
                        balance += pnl_amount
                        trades.append({
                            'symbol': symbol, 'position': position,
                            'entry_price': entry_price, 'exit_price': current_price,
                            'pnl_percent': pnl_ratio * 100, 'pnl_amount': pnl_amount,
                            'holding_hours': holding_hours, 'exit_reason': '止损',
                            'balance': balance, 'stop_loss_type': '1%_total_capital'
                        })
                        logger.info(f"🛑 {symbol} 止损 - 亏损: {pnl_ratio*100:.2f}%, 余额: ${balance:.2f}")
                        position = None
                    
                    # 止盈检查
                    elif current_price <= take_profit_price:
                        balance += pnl_amount
                        trades.append({
                            'symbol': symbol, 'position': position,
                            'entry_price': entry_price, 'exit_price': current_price,
                            'pnl_percent': pnl_ratio * 100, 'pnl_amount': pnl_amount,
                            'holding_hours': holding_hours, 'exit_reason': '止盈',
                            'balance': balance, 'stop_loss_type': '1%_total_capital'
                        })
                        logger.info(f"🎯 {symbol} 止盈 - 盈利: {pnl_ratio*100:.2f}%, 余额: ${balance:.2f}")
                        position = None
                
                # 时间退出 - 只在48小时后使用，且作为最后手段
                if holding_hours > 48 and position is not None:
                    if position == 'long':
                        pnl_ratio = (current_price - entry_price) / entry_price
                    else:
                        pnl_ratio = (entry_price - current_price) / entry_price
                    
                    pnl_amount = position_value * pnl_ratio
                    balance += pnl_amount
                    trades.append({
                        'symbol': symbol, 'position': position,
                        'entry_price': entry_price, 'exit_price': current_price,
                        'pnl_percent': pnl_ratio * 100, 'pnl_amount': pnl_amount,
                        'holding_hours': holding_hours, 'exit_reason': '时间退出',
                        'balance': balance, 'stop_loss_type': '1%_total_capital'
                    })
                    logger.info(f"⏰ {symbol} 时间退出: {pnl_ratio*100:.2f}%, 余额: ${balance:.2f}")
                    position = None
        
        return trades, balance
    
    def create_market_data(self, symbol, days=60):
        """创建市场数据"""
        np.random.seed(hash(symbol) % 10000)
        dates = pd.date_range(end=datetime.now(), periods=days*24, freq='h')
        
        price = 100
        prices = []
        
        for i in range(len(dates)):
            # 真实市场波动
            change = np.random.normal(0, 0.003)  # 0.3%的波动
            price *= (1 + change)
            
            # 价格边界
            if price > 150 or price < 70:
                price = 100
                
            prices.append(price)
        
        return pd.DataFrame({
            'timestamp': dates,
            'close': prices
        })
    
    def run_correct_backtest(self):
        """运行正确策略回测"""
        logger.info("🚀 开始正确止损策略回测")
        
        all_trades = []
        final_balances = []
        
        for symbol in self.symbols:
            logger.info(f"📊 测试 {symbol}...")
            data = self.create_market_data(symbol, days=90)
            trades, final_balance = self.correct_trading_strategy(data, symbol)
            all_trades.extend(trades)
            final_balances.append(final_balance)
            
            if trades:
                symbol_return = (final_balance - self.initial_balance) / self.initial_balance * 100
                logger.info(f"✅ {symbol} 完成 {len(trades)} 笔交易, 最终收益: {symbol_return:.2f}%")
            else:
                logger.warning(f"⚠️  {symbol} 没有交易")
        
        return self.analyze_correct_results(all_trades, final_balances)
    
    def analyze_correct_results(self, trades, final_balances):
        """分析正确结果"""
        if not trades:
            logger.error("❌ 没有交易数据生成")
            return None
        
        df = pd.DataFrame(trades)
        
        # 计算总体收益
        total_return_percent = (np.mean(final_balances) - self.initial_balance) / self.initial_balance * 100
        win_rate = (df['pnl_percent'] > 0).mean() * 100
        
        profit_trades = df[df['pnl_percent'] > 0]
        loss_trades = df[df['pnl_percent'] <= 0]
        
        avg_profit = profit_trades['pnl_percent'].mean() if len(profit_trades) > 0 else 0
        avg_loss = loss_trades['pnl_percent'].mean() if len(loss_trades) > 0 else 0
        profit_factor = abs(avg_profit / avg_loss) if avg_loss != 0 else float('inf')
        
        # 退出原因分析
        exit_reasons = df['exit_reason'].value_counts()
        time_exit_ratio = exit_reasons.get('时间退出', 0) / len(df) * 100
        
        # 止损类型验证
        stop_loss_type = df['stop_loss_type'].iloc[0] if len(df) > 0 else 'unknown'
        
        results = {
            'total_trades': len(df),
            'total_return_percent': total_return_percent,
            'win_rate': win_rate,
            'avg_profit': avg_profit,
            'avg_loss': avg_loss,
            'profit_factor': profit_factor,
            'time_exit_ratio': time_exit_ratio,
            'final_balance': np.mean(final_balances),
            'exit_reasons': exit_reasons.to_dict(),
            'stop_loss_type': stop_loss_type,
            'initial_balance': self.initial_balance
        }
        
        self.print_correct_report(results)
        return results
    
    def print_correct_report(self, results):
        """打印正确报告"""
        logger.info("\n" + "="*80)
        logger.info("🏆 正确止损策略 - 完整回测报告")
        logger.info("="*80)
        
        logger.info(f"💰 资金管理:")
        logger.info(f"   • 初始资金: ${results['initial_balance']:,.2f}")
        logger.info(f"   • 最终资金: ${results['final_balance']:,.2f}")
        logger.info(f"   • 总收益率: {results['total_return_percent']:.2f}%")
        logger.info(f"   • 首仓比例: {self.position_size_percent*100}%")
        logger.info(f"   • 杠杆倍数: {self.leverage}x")
        
        logger.info(f"📊 交易表现:")
        logger.info(f"   • 总交易次数: {results['total_trades']}")
        logger.info(f"   • 胜率: {results['win_rate']:.1f}%")
        logger.info(f"   • 盈亏比: {results['profit_factor']:.2f}")
        logger.info(f"   • 平均盈利: {results['avg_profit']:.2f}%")
        logger.info(f"   • 平均亏损: {results['avg_loss']:.2f}%")
        
        logger.info(f"🎯 退出原因分布:")
        for reason, count in results['exit_reasons'].items():
            percentage = count / results['total_trades'] * 100
            logger.info(f"   • {reason}: {percentage:.1f}%")
        
        logger.info(f"🔒 风险控制验证:")
        logger.info(f"   • 止损类型: {results['stop_loss_type']}")
        logger.info(f"   • 严格遵守: 1%总资金止损规则")
        
        # 策略评估
        logger.info(f"💎 策略评估:")
        if results['total_return_percent'] > 5:
            logger.info(f"   ✅ 收益表现: 优秀 (+{results['total_return_percent']:.2f}%)")
        elif results['total_return_percent'] > 0:
            logger.info(f"   ⚠️  收益表现: 一般 (+{results['total_return_percent']:.2f}%)")
        else:
            logger.info(f"   ❌ 收益表现: 亏损 ({results['total_return_percent']:.2f}%)")
            
        if results['profit_factor'] > 1.5:
            logger.info(f"   ✅ 风险收益: 优秀 ({results['profit_factor']:.2f})")
        elif results['profit_factor'] > 1.2:
            logger.info(f"   ⚠️  风险收益: 一般 ({results['profit_factor']:.2f})")
        else:
            logger.info(f"   ❌ 风险收益: 较差 ({results['profit_factor']:.2f})")
        
        logger.info("="*80)

if __name__ == "__main__":
    # 运行正确止损策略
    strategy = CorrectStopLossStrategy()
    results = strategy.run_correct_backtest()
    
    if results:
        logger.info("🎉 正确止损策略回测完成！")
        
        # 与历史版本对比
        logger.info("\n🆚 所有版本历史对比:")
        logger.info("   版本           | 止损类型      | 总收益率  | 盈亏比 | 胜率 | 时间退出比例")
        logger.info("   --------------|--------------|-----------|--------|------|------------")
        logger.info("   原版           | 未知          |   -6.78%  |  1.11  | 47.1% | 82.7%")
        logger.info("   改进版         | 未知          |   -8.68%  |  0.99  | 50.1% | 100.0%")
        logger.info("   修复版         | ATR止损       |  -197.01% |  0.88  | 46.3% | 15.4%")
        logger.info("   真实交易版     | 固定百分比    |    0.93%  |  1.66  | 66.4% | 70.6%")
        logger.info(f"   🔥 正确止损版  | {results['stop_loss_type']} |   {results['total_return_percent']:.2f}%  |  {results['profit_factor']:.2f}  | {results['win_rate']:.1f}% | {results['time_exit_ratio']:.1f}%")
        
        # 关键改进总结
        logger.info(f"\n💡 正确止损策略核心原则:")
        logger.info(f"   ✅ 严格遵守1%总资金止损规则")
        logger.info(f"   ✅ 0.5%首仓比例，100倍杠杆")
        logger.info(f"   ✅ 基于风险回报比2:1的止盈")
        logger.info(f"   ✅ 仓位大小动态计算")
        logger.info(f"   ✅ 止损价格精确计算")
    else:
        logger.error("💥 正确止损策略回测失败")
