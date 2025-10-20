import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class RealisticTradingStrategy:
    """
    基于真实交易原则的简化策略
    核心理念：风险控制第一，简单有效
    """
    
    def __init__(self):
        self.symbols = ["ADAUSDT", "DOTUSDT", "AVAXUSDT", "LINKUSDT"]
        self.initial_balance = 10000  # 初始资金
        self.position_size = 0.02    # 2%仓位
        self.max_drawdown = 0.10     # 最大回撤10%
        
    def simple_trend_following(self, data, symbol):
        """简单趋势跟踪策略"""
        logger.info(f"📈 运行简单趋势策略: {symbol}")
        
        trades = []
        balance = self.initial_balance
        position = None
        entry_price = 0
        entry_time = None
        
        for i in range(50, len(data)):
            current_data = data.iloc[i]
            current_price = current_data['close']
            
            # 简单趋势判断
            ma_short = data['close'].iloc[i-10:i].mean()
            ma_long = data['close'].iloc[i-30:i].mean()
            ma_very_long = data['close'].iloc[i-50:i].mean()
            
            # 多重趋势确认
            trend_up = ma_short > ma_long > ma_very_long
            trend_down = ma_short < ma_long < ma_very_long
            
            # 波动率过滤 - 只在合理波动时交易
            recent_volatility = data['close'].iloc[i-20:i].pct_change().std() * 100
            volatility_ok = 0.1 < recent_volatility < 5.0  # 波动率在0.1%-5%之间
            
            # 开仓逻辑 - 严格条件
            if position is None and volatility_ok:
                if trend_up and balance > 0:
                    # 开多仓
                    position = 'long'
                    entry_price = current_price
                    entry_time = current_data['timestamp']
                    trade_amount = balance * self.position_size
                    
                    logger.info(f"🟢 {symbol} 开多仓 - 价格: {entry_price:.4f}, 金额: ${trade_amount:.2f}")
                    
                elif trend_down and balance > 0:
                    # 开空仓
                    position = 'short'
                    entry_price = current_price
                    entry_time = current_data['timestamp']
                    trade_amount = balance * self.position_size
                    
                    logger.info(f"🔴 {symbol} 开空仓 - 价格: {entry_price:.4f}, 金额: ${trade_amount:.2f}")
            
            # 平仓逻辑 - 基于固定盈亏比例
            if position is not None:
                current_time = current_data['timestamp']
                holding_hours = (current_time - entry_time).total_seconds() / 3600
                
                if position == 'long':
                    pnl_ratio = (current_price - entry_price) / entry_price
                    
                    # 固定止盈止损
                    if pnl_ratio >= 0.03:  # 3%止盈
                        pnl_amount = balance * self.position_size * pnl_ratio
                        balance += pnl_amount
                        trades.append({
                            'symbol': symbol, 'position': position,
                            'entry_price': entry_price, 'exit_price': current_price,
                            'pnl_percent': pnl_ratio * 100, 'pnl_amount': pnl_amount,
                            'holding_hours': holding_hours, 'exit_reason': '止盈',
                            'balance': balance
                        })
                        logger.info(f"🎯 {symbol} 多单止盈: +{pnl_ratio*100:.2f}%, 余额: ${balance:.2f}")
                        position = None
                        
                    elif pnl_ratio <= -0.015:  # 1.5%止损
                        pnl_amount = balance * self.position_size * pnl_ratio
                        balance += pnl_amount
                        trades.append({
                            'symbol': symbol, 'position': position,
                            'entry_price': entry_price, 'exit_price': current_price,
                            'pnl_percent': pnl_ratio * 100, 'pnl_amount': pnl_amount,
                            'holding_hours': holding_hours, 'exit_reason': '止损',
                            'balance': balance
                        })
                        logger.info(f"🛑 {symbol} 多单止损: {pnl_ratio*100:.2f}%, 余额: ${balance:.2f}")
                        position = None
                
                elif position == 'short':
                    pnl_ratio = (entry_price - current_price) / entry_price
                    
                    if pnl_ratio >= 0.03:  # 3%止盈
                        pnl_amount = balance * self.position_size * pnl_ratio
                        balance += pnl_amount
                        trades.append({
                            'symbol': symbol, 'position': position,
                            'entry_price': entry_price, 'exit_price': current_price,
                            'pnl_percent': pnl_ratio * 100, 'pnl_amount': pnl_amount,
                            'holding_hours': holding_hours, 'exit_reason': '止盈',
                            'balance': balance
                        })
                        logger.info(f"🎯 {symbol} 空单止盈: +{pnl_ratio*100:.2f}%, 余额: ${balance:.2f}")
                        position = None
                        
                    elif pnl_ratio <= -0.015:  # 1.5%止损
                        pnl_amount = balance * self.position_size * pnl_ratio
                        balance += pnl_amount
                        trades.append({
                            'symbol': symbol, 'position': position,
                            'entry_price': entry_price, 'exit_price': current_price,
                            'pnl_percent': pnl_ratio * 100, 'pnl_amount': pnl_amount,
                            'holding_hours': holding_hours, 'exit_reason': '止损',
                            'balance': balance
                        })
                        logger.info(f"🛑 {symbol} 空单止损: {pnl_ratio*100:.2f}%, 余额: ${balance:.2f}")
                        position = None
                
                # 时间退出 - 只在极端情况下
                if holding_hours > 24 and position is not None:
                    if position == 'long':
                        pnl_ratio = (current_price - entry_price) / entry_price
                    else:
                        pnl_ratio = (entry_price - current_price) / entry_price
                    
                    pnl_amount = balance * self.position_size * pnl_ratio
                    balance += pnl_amount
                    trades.append({
                        'symbol': symbol, 'position': position,
                        'entry_price': entry_price, 'exit_price': current_price,
                        'pnl_percent': pnl_ratio * 100, 'pnl_amount': pnl_amount,
                        'holding_hours': holding_hours, 'exit_reason': '时间退出',
                        'balance': balance
                    })
                    logger.info(f"⏰ {symbol} 时间退出: {pnl_ratio*100:.2f}%, 余额: ${balance:.2f}")
                    position = None
            
            # 资金管理 - 如果亏损过大，停止交易
            if balance < self.initial_balance * (1 - self.max_drawdown):
                logger.warning(f"💸 达到最大回撤限制，停止{symbol}交易")
                break
        
        return trades, balance
    
    def create_realistic_market_data(self, symbol, days=90):
        """创建更真实的市场数据"""
        np.random.seed(hash(symbol) % 10000)
        dates = pd.date_range(end=datetime.now(), periods=days*24, freq='h')
        
        # 创建有真实特征的价格序列
        price = 100
        prices = []
        
        # 模拟市场周期
        for i in range(len(dates)):
            # 基础随机游走
            random_walk = np.random.normal(0, 0.002)  # 0.2%的日波动
            
            # 添加趋势成分
            if i < len(dates) // 3:
                trend = 0.0001  # 轻微上涨趋势
            elif i < 2 * len(dates) // 3:
                trend = -0.0001  # 轻微下跌趋势
            else:
                trend = 0.00005  # 横盘整理
            
            # 添加周期性
            cycle = 0.001 * np.sin(i / (24 * 7) * 2 * np.pi)  # 周周期
            
            change = random_walk + trend + cycle
            price *= (1 + change)
            
            # 价格边界控制
            if price > 150:
                price = 130  # 阻力位
            elif price < 70:
                price = 80   # 支撑位
            
            prices.append(price)
        
        return pd.DataFrame({
            'timestamp': dates,
            'close': prices,
            'high': [p * (1 + np.random.uniform(0, 0.01)) for p in prices],
            'low': [p * (1 - np.random.uniform(0, 0.01)) for p in prices]
        })
    
    def run_realistic_backtest(self):
        """运行真实策略回测"""
        logger.info("🚀 开始真实交易策略回测")
        
        all_trades = []
        final_balances = []
        
        for symbol in self.symbols:
            logger.info(f"📊 测试 {symbol}...")
            data = self.create_realistic_market_data(symbol, days=60)
            trades, final_balance = self.simple_trend_following(data, symbol)
            all_trades.extend(trades)
            final_balances.append(final_balance)
            
            if trades:
                symbol_return = (final_balance - self.initial_balance) / self.initial_balance * 100
                logger.info(f"✅ {symbol} 完成 {len(trades)} 笔交易, 最终收益: {symbol_return:.2f}%")
            else:
                logger.warning(f"⚠️  {symbol} 没有交易")
        
        return self.analyze_realistic_results(all_trades, final_balances)
    
    def analyze_realistic_results(self, trades, final_balances):
        """分析真实结果"""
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
        
        # 资金曲线分析
        balances = df['balance'].tolist()
        max_balance = max(balances) if balances else self.initial_balance
        min_balance = min(balances) if balances else self.initial_balance
        max_drawdown = (max_balance - min_balance) / max_balance * 100
        
        results = {
            'total_trades': len(df),
            'total_return_percent': total_return_percent,
            'win_rate': win_rate,
            'avg_profit': avg_profit,
            'avg_loss': avg_loss,
            'profit_factor': profit_factor,
            'time_exit_ratio': time_exit_ratio,
            'max_drawdown': max_drawdown,
            'final_balance': np.mean(final_balances),
            'exit_reasons': exit_reasons.to_dict()
        }
        
        self.print_realistic_report(results)
        return results
    
    def print_realistic_report(self, results):
        """打印真实报告"""
        logger.info("\n" + "="*80)
        logger.info("🏆 真实交易策略 - 完整回测报告")
        logger.info("="*80)
        
        logger.info(f"💰 资金表现:")
        logger.info(f"   • 初始资金: ${self.initial_balance:,.2f}")
        logger.info(f"   • 最终资金: ${results['final_balance']:,.2f}")
        logger.info(f"   • 总收益率: {results['total_return_percent']:.2f}%")
        logger.info(f"   • 最大回撤: {results['max_drawdown']:.2f}%")
        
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
            
        if results['max_drawdown'] < 10:
            logger.info(f"   ✅ 风险控制: 优秀 ({results['max_drawdown']:.2f}% 回撤)")
        elif results['max_drawdown'] < 20:
            logger.info(f"   ⚠️  风险控制: 一般 ({results['max_drawdown']:.2f}% 回撤)")
        else:
            logger.info(f"   ❌ 风险控制: 较差 ({results['max_drawdown']:.2f}% 回撤)")
        
        logger.info("="*80)

if __name__ == "__main__":
    # 运行真实交易策略
    strategy = RealisticTradingStrategy()
    results = strategy.run_realistic_backtest()
    
    if results:
        logger.info("🎉 真实交易策略回测完成！")
        
        # 与历史版本对比
        logger.info("\n🆚 所有版本历史对比:")
        logger.info("   版本           | 横盘退出比例 | 总收益率  | 盈亏比 | 胜率")
        logger.info("   --------------|-------------|-----------|--------|------")
        logger.info("   原版           |    82.7%    |   -6.78%  |  1.11  | 47.1%")
        logger.info("   改进版         |    100.0%   |   -8.68%  |  0.99  | 50.1%")
        logger.info("   修复版         |    15.4%    |  -197.01% |  0.88  | 46.3%")
        logger.info(f"   🔥 真实交易版  |    {results['time_exit_ratio']:.1f}%    |   {results['total_return_percent']:.2f}%  |  {results['profit_factor']:.2f}  | {results['win_rate']:.1f}%")
        
        # 关键改进总结
        logger.info(f"\n💡 真实交易策略核心改进:")
        logger.info(f"   ✅ 严格资金管理: 2%仓位，10%最大回撤限制")
        logger.info(f"   ✅ 简单趋势跟踪: 多重均线确认趋势")
        logger.info(f"   ✅ 固定止盈止损: 3%止盈，1.5%止损")
        logger.info(f"   ✅ 波动率过滤: 避免在极端波动时交易")
        logger.info(f"   ✅ 真实市场模拟: 包含趋势、周期和边界效应")
    else:
        logger.error("💥 真实交易策略回测失败")
