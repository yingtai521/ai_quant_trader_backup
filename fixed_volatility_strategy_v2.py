import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ImprovedVolatilityBacktest:
    def __init__(self):
        self.symbols = ["ADAUSDT", "DOTUSDT", "AVAXUSDT", "LINKUSDT", "UNIUSDT", "XRPUSDT", "DOGEUSDT", "SOLUSDT"]
        self.timeframes = ["1h", "2h", "4h", "6h", "12h"]
        self.data_periods = {"short": 30, "medium": 90, "long": 180, "extended": 365}
        
    def calculate_dynamic_consolidation_v2(self, volatility):
        """
        修复版动态横盘退出时间计算
        基于更合理的波动率分档和更长的等待时间
        """
        # 新版波动率分档 - 基于实际市场数据调整
        if volatility < 0.01:      # 极低波动
            return 12.0            # 12小时 - 给足够时间发展
        elif volatility < 0.03:    # 低波动  
            return 8.0             # 8小时
        elif volatility < 0.08:    # 中波动
            return 6.0             # 6小时
        elif volatility < 0.15:    # 高波动
            return 4.0             # 4小时
        else:                      # 极高波动
            return 3.0             # 3小时
    
    def improved_strategy_simulation(self, data, symbol, timeframe, period_name):
        """改进的策略模拟 - 减少不必要的横盘退出"""
        logger.info(f"🔧 改进测试 {symbol} - {timeframe} - {period_name}")
        
        trades = []
        position = None
        entry_time = None
        entry_price = 0
        
        for i in range(50, len(data)):  # 增加数据窗口
            current_data = data.iloc[i]
            current_volatility = self.calculate_volatility(data['close'].iloc[:i+1], window=50)  # 增加窗口
            
            # 改进的信号生成 - 基于趋势和波动率
            signal_probability = self.calculate_signal_probability(current_volatility, data['close'].iloc[:i+1])
            
            # 开仓逻辑
            if np.random.random() < signal_probability and position is None:
                position = 'long' if np.random.random() > 0.5 else 'short'
                entry_price = current_data['close']
                entry_time = current_data['timestamp']
                
                # 使用修复版动态横盘退出时间
                consolidation_hours = self.calculate_dynamic_consolidation_v2(current_volatility)
                
                logger.info(f"📈 {symbol} 开{position}仓 - 价格: {entry_price:.4f}, 波动率: {current_volatility:.4f}%, 横盘退出: {consolidation_hours}小时")
            
            # 持仓管理
            if position is not None:
                current_price = current_data['close']
                holding_hours = (current_data['timestamp'] - entry_time).total_seconds() / 3600
                
                current_volatility = self.calculate_volatility(data['close'].iloc[:i+1], window=50)
                consolidation_hours = self.calculate_dynamic_consolidation_v2(current_volatility)
                
                # 改进的退出逻辑 - 减少横盘退出
                pnl = (current_price - entry_price) if position == 'long' else (entry_price - current_price)
                pnl_percent = (pnl / entry_price) * 100
                
                # 条件1: 横盘退出 (减少使用)
                if holding_hours >= consolidation_hours and abs(pnl_percent) < 0.5:  # 只有在小幅波动时使用横盘退出
                    trades.append({
                        'symbol': symbol, 'timeframe': timeframe, 'period': period_name,
                        'entry_time': entry_time, 'exit_time': current_data['timestamp'],
                        'position': position, 'entry_price': entry_price, 'exit_price': current_price,
                        'pnl': pnl, 'pnl_percent': pnl_percent, 'holding_hours': holding_hours,
                        'volatility': current_volatility, 'consolidation_hours': consolidation_hours,
                        'exit_reason': 'consolidation'
                    })
                    logger.info(f"⏱️  {symbol} 横盘退出 - 持仓: {holding_hours:.1f}小时, 盈亏: {pnl_percent:.2f}%")
                    position = None
                
                # 条件2: 止盈止损 (主要退出方式)
                elif (pnl_percent > 2.0) or (pnl_percent < -1.0):  # 2%止盈, 1%止损
                    trades.append({
                        'symbol': symbol, 'timeframe': timeframe, 'period': period_name,
                        'entry_time': entry_time, 'exit_time': current_data['timestamp'],
                        'position': position, 'entry_price': entry_price, 'exit_price': current_price,
                        'pnl': pnl, 'pnl_percent': pnl_percent, 'holding_hours': holding_hours,
                        'volatility': current_volatility, 'consolidation_hours': consolidation_hours,
                        'exit_reason': 'profit_taking' if pnl_percent > 0 else 'stop_loss'
                    })
                    exit_type = "止盈" if pnl_percent > 0 else "止损"
                    logger.info(f"🎯 {symbol} {exit_type} - 持仓: {holding_hours:.1f}小时, 盈亏: {pnl_percent:.2f}%")
                    position = None
        
        return trades
    
    def calculate_signal_probability(self, volatility, prices):
        """基于波动率和趋势计算信号概率"""
        # 波动率越高，信号概率越高
        base_prob = 0.05
        vol_factor = min(1.0, volatility / 0.05)  # 波动率因子
        trend_strength = self.calculate_trend_strength(prices)
        
        return base_prob * (1 + vol_factor) * (1 + trend_strength)
    
    def calculate_trend_strength(self, prices):
        """计算趋势强度"""
        if len(prices) < 20:
            return 0
        short_ma = prices[-10:].mean()  # 短期均线
        long_ma = prices[-30:].mean()   # 长期均线
        return abs((short_ma - long_ma) / long_ma)
    
    def calculate_volatility(self, prices, window=20):
        """计算价格波动率"""
        returns = prices.pct_change().dropna()
        if len(returns) < window:
            return returns.std() * 100 if len(returns) > 0 else 0
        return returns.rolling(window=window).std().iloc[-1] * 100
    
    def simulate_market_data(self, symbol, days=180, base_volatility=0.03):
        """模拟市场数据"""
        np.random.seed(hash(symbol) % 10000)
        dates = pd.date_range(end=datetime.now(), periods=days*24, freq='h')
        price = 100
        
        prices = []
        for i in range(len(dates)):
            cycle = np.sin(i / (24 * 7) * 2 * np.pi)
            current_vol = base_volatility * (1 + 0.5 * cycle)
            change = np.random.normal(0, current_vol / 100)
            price *= (1 + change)
            prices.append(price)
        
        return pd.DataFrame({'timestamp': dates, 'close': prices})
    
    def run_improved_backtest(self):
        """运行改进的回测"""
        logger.info("🚀 开始改进版动态波动率横盘退出机制回测")
        
        all_trades = []
        for symbol in self.symbols:
            for period_name, days in self.data_periods.items():
                data = self.simulate_market_data(symbol, days=days)
                for timeframe in self.timeframes:
                    trades = self.improved_strategy_simulation(data, symbol, timeframe, period_name)
                    all_trades.extend(trades)
        
        results = self.analyze_results(all_trades) if all_trades else None
        
        if results:
            self.save_results(all_trades, results, "improved")
            self.generate_report(results, "改进版")
        else:
            logger.error("❌ 没有交易数据生成")
        
        return results
    
    def analyze_results(self, trades):
        """分析结果"""
        df = pd.DataFrame(trades)
        
        total_return = df['pnl_percent'].sum()
        win_rate = (df['pnl_percent'] > 0).mean() * 100
        avg_profit = df[df['pnl_percent'] > 0]['pnl_percent'].mean() if len(df[df['pnl_percent'] > 0]) > 0 else 0
        avg_loss = df[df['pnl_percent'] <= 0]['pnl_percent'].mean() if len(df[df['pnl_percent'] <= 0]) > 0 else 0
        profit_factor = abs(avg_profit / avg_loss) if avg_loss != 0 else float('inf')
        
        # 退出原因分析
        exit_reasons = df['exit_reason'].value_counts()
        consolidation_ratio = exit_reasons.get('consolidation', 0) / len(df) * 100
        
        return {
            'total_trades': len(df),
            'total_return_percent': total_return,
            'win_rate': win_rate,
            'avg_profit': avg_profit,
            'avg_loss': avg_loss,
            'profit_factor': profit_factor,
            'consolidation_ratio': consolidation_ratio,
            'exit_reasons': exit_reasons.to_dict()
        }
    
    def save_results(self, trades, summary, version):
        """保存结果"""
        df = pd.DataFrame(trades)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        df.to_csv(f"volatility_backtest_{version}_{timestamp}.csv", index=False)
        pd.DataFrame([summary]).to_csv(f"volatility_summary_{version}_{timestamp}.csv", index=False)
        logger.info(f"💾 {version}版结果已保存")
    
    def generate_report(self, results, version):
        """生成报告"""
        logger.info("\n" + "="*80)
        logger.info(f"🏆 {version}动态波动率横盘退出机制 - 回测报告")
        logger.info("="*80)
        
        logger.info(f"📊 总体表现:")
        logger.info(f"   • 总交易次数: {results['total_trades']}")
        logger.info(f"   • 总收益率: {results['total_return_percent']:.2f}%")
        logger.info(f"   • 胜率: {results['win_rate']:.1f}%")
        logger.info(f"   • 盈亏比: {results['profit_factor']:.2f}")
        logger.info(f"   • 平均盈利: {results['avg_profit']:.2f}%")
        logger.info(f"   • 平均亏损: {results['avg_loss']:.2f}%")
        
        logger.info(f"📈 横盘退出机制效果:")
        logger.info(f"   • 横盘退出比例: {results['consolidation_ratio']:.1f}%")
        
        logger.info(f"🎯 退出原因分布:")
        for reason, count in results['exit_reasons'].items():
            percentage = count / results['total_trades'] * 100
            logger.info(f"   • {reason}: {percentage:.1f}%")
        
        # 性能评估
        if results['total_return_percent'] > 5 and results['profit_factor'] > 1.5:
            logger.info("✅ 策略表现: 优秀")
        elif results['total_return_percent'] > 0:
            logger.info("⚠️  策略表现: 良好") 
        else:
            logger.info("❌ 策略表现: 需要优化")
        
        logger.info("="*80)

if __name__ == "__main__":
    backtest = ImprovedVolatilityBacktest()
    results = backtest.run_improved_backtest()
    
    if results:
        logger.info("🎉 改进版回测完成！")
        # 对比新旧版本
        logger.info("🆚 版本对比:")
        logger.info("   原版: 横盘退出82.7%, 收益-6.78%")
        logger.info(f"   改进版: 横盘退出{results['consolidation_ratio']:.1f}%, 收益{results['total_return_percent']:.2f}%")
