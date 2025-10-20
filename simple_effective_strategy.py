import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SimpleEffectiveStrategy:
    """
    简单有效的动态波动率策略
    核心思想: 止盈止损为主，横盘退出为辅
    """
    
    def __init__(self):
        self.symbols = ["ADAUSDT", "DOTUSDT", "AVAXUSDT", "LINKUSDT", "UNIUSDT", "XRPUSDT", "DOGEUSDT", "SOLUSDT"]
        
    def calculate_atr(self, high, low, close, period=14):
        """计算平均真实波幅(ATR)"""
        tr = []
        for i in range(1, len(high)):
            tr1 = high[i] - low[i]
            tr2 = abs(high[i] - close[i-1])
            tr3 = abs(low[i] - close[i-1])
            tr.append(max(tr1, tr2, tr3))
        
        if len(tr) < period:
            return np.mean(tr) if tr else 0
        
        return pd.Series(tr).rolling(period).mean().iloc[-1]
    
    def simple_volatility_strategy(self, data, symbol):
        """简单有效的波动率策略"""
        logger.info(f"🎯 运行简单有效策略: {symbol}")
        
        trades = []
        position = None
        entry_price = 0
        entry_time = None
        
        for i in range(20, len(data)):
            current_data = data.iloc[i]
            current_price = current_data['close']
            
            # 简化的信号生成 - 基于价格突破
            if i > 50:  # 确保有足够数据
                short_ma = data['close'].iloc[i-10:i].mean()
                long_ma = data['close'].iloc[i-50:i].mean()
                
                # 简单的趋势信号
                if short_ma > long_ma and position is None:
                    # 开多仓
                    position = 'long'
                    entry_price = current_price
                    entry_time = current_data['timestamp']
                    
                    # 基于ATR设置止盈止损
                    atr = self.calculate_atr(
                        data['high'].iloc[i-14:i] if 'high' in data.columns else data['close'].iloc[i-14:i] + 0.1,
                        data['low'].iloc[i-14:i] if 'low' in data.columns else data['close'].iloc[i-14:i] - 0.1,
                        data['close'].iloc[i-14:i]
                    )
                    
                    # 动态止盈止损
                    take_profit = entry_price + (atr * 1.5)  # 1.5倍ATR止盈
                    stop_loss = entry_price - (atr * 1.0)    # 1倍ATR止损
                    
                    logger.info(f"📈 {symbol} 开多仓 - 价格: {entry_price:.4f}, 止盈: {take_profit:.4f}, 止损: {stop_loss:.4f}")
                
                elif short_ma < long_ma and position is None:
                    # 开空仓
                    position = 'short' 
                    entry_price = current_price
                    entry_time = current_data['timestamp']
                    
                    atr = self.calculate_atr(
                        data['high'].iloc[i-14:i] if 'high' in data.columns else data['close'].iloc[i-14:i] + 0.1,
                        data['low'].iloc[i-14:i] if 'low' in data.columns else data['close'].iloc[i-14:i] - 0.1,
                        data['close'].iloc[i-14:i]
                    )
                    
                    take_profit = entry_price - (atr * 1.5)  # 1.5倍ATR止盈
                    stop_loss = entry_price + (atr * 1.0)    # 1倍ATR止损
                    
                    logger.info(f"📉 {symbol} 开空仓 - 价格: {entry_price:.4f}, 止盈: {take_profit:.4f}, 止损: {stop_loss:.4f}")
            
            # 持仓管理 - 主要基于止盈止损
            if position is not None:
                current_time = current_data['timestamp']
                holding_hours = (current_time - entry_time).total_seconds() / 3600
                
                # 计算当前盈亏
                if position == 'long':
                    pnl = current_price - entry_price
                    pnl_percent = (pnl / entry_price) * 100
                    
                    # 止盈止损检查
                    if current_price >= take_profit or current_price <= stop_loss:
                        exit_reason = "止盈" if current_price >= take_profit else "止损"
                        trades.append({
                            'symbol': symbol, 'position': position,
                            'entry_price': entry_price, 'exit_price': current_price,
                            'pnl': pnl, 'pnl_percent': pnl_percent,
                            'holding_hours': holding_hours, 'exit_reason': exit_reason
                        })
                        logger.info(f"🎯 {symbol} {exit_reason} - 盈亏: {pnl_percent:.2f}%, 持仓: {holding_hours:.1f}小时")
                        position = None
                
                elif position == 'short':
                    pnl = entry_price - current_price
                    pnl_percent = (pnl / entry_price) * 100
                    
                    if current_price <= take_profit or current_price >= stop_loss:
                        exit_reason = "止盈" if current_price <= take_profit else "止损"
                        trades.append({
                            'symbol': symbol, 'position': position,
                            'entry_price': entry_price, 'exit_price': current_price,
                            'pnl': pnl, 'pnl_percent': pnl_percent,
                            'holding_hours': holding_hours, 'exit_reason': exit_reason
                        })
                        logger.info(f"�� {symbol} {exit_reason} - 盈亏: {pnl_percent:.2f}%, 持仓: {holding_hours:.1f}小时")
                        position = None
                
                # 横盘退出 - 只在极端情况下使用 (48小时无触发止盈止损)
                if holding_hours > 48 and position is not None:
                    trades.append({
                        'symbol': symbol, 'position': position,
                        'entry_price': entry_price, 'exit_price': current_price,
                        'pnl': pnl, 'pnl_percent': pnl_percent,
                        'holding_hours': holding_hours, 'exit_reason': '横盘退出'
                    })
                    logger.info(f"⏱️  {symbol} 横盘退出 - 盈亏: {pnl_percent:.2f}%, 持仓: {holding_hours:.1f}小时")
                    position = None
        
        return trades
    
    def simulate_realistic_data(self, symbol, days=90):
        """模拟更真实的市场数据"""
        np.random.seed(hash(symbol) % 10000)
        dates = pd.date_range(end=datetime.now(), periods=days*24, freq='h')
        
        # 生成有趋势的价格序列
        price = 100
        prices = []
        
        # 添加随机趋势
        trend = np.random.choice([-0.001, 0, 0.001])  # 随机趋势方向
        
        for i in range(len(dates)):
            # 基础波动
            volatility = 0.02 + abs(trend) * 10  # 趋势越强波动越大
            change = np.random.normal(trend, volatility/100)
            price *= (1 + change)
            
            # 防止价格无限上涨或下跌
            if price > 200 or price < 50:
                price = 100  # 重置
            
            prices.append(price)
        
        df = pd.DataFrame({'timestamp': dates, 'close': prices})
        
        # 添加高低价模拟
        df['high'] = df['close'] * (1 + np.random.uniform(0, 0.01, len(df)))
        df['low'] = df['close'] * (1 - np.random.uniform(0, 0.01, len(df)))
        
        return df
    
    def run_simple_backtest(self):
        """运行简单策略回测"""
        logger.info("🚀 开始简单有效策略回测")
        
        all_trades = []
        for symbol in self.symbols[:4]:  # 先测试4个币种加快速度
            data = self.simulate_realistic_data(symbol, days=60)
            trades = self.simple_volatility_strategy(data, symbol)
            all_trades.extend(trades)
        
        return self.analyze_performance(all_trades)
    
    def analyze_performance(self, trades):
        """分析性能"""
        if not trades:
            logger.error("❌ 没有交易数据")
            return None
        
        df = pd.DataFrame(trades)
        
        total_return = df['pnl_percent'].sum()
        win_rate = (df['pnl_percent'] > 0).mean() * 100
        profit_trades = df[df['pnl_percent'] > 0]
        loss_trades = df[df['pnl_percent'] <= 0]
        
        avg_profit = profit_trades['pnl_percent'].mean() if len(profit_trades) > 0 else 0
        avg_loss = loss_trades['pnl_percent'].mean() if len(loss_trades) > 0 else 0
        profit_factor = abs(avg_profit / avg_loss) if avg_loss != 0 else float('inf')
        
        # 退出原因分析
        exit_reasons = df['exit_reason'].value_counts()
        
        results = {
            'total_trades': len(df),
            'total_return_percent': total_return,
            'win_rate': win_rate,
            'avg_profit': avg_profit,
            'avg_loss': avg_loss,
            'profit_factor': profit_factor,
            'exit_reasons': exit_reasons.to_dict()
        }
        
        self.print_results(results)
        return results
    
    def print_results(self, results):
        """打印结果"""
        logger.info("\n" + "="*60)
        logger.info("🏆 简单有效策略 - 回测结果")
        logger.info("="*60)
        
        logger.info(f"📊 总体表现:")
        logger.info(f"   • 总交易次数: {results['total_trades']}")
        logger.info(f"   • 总收益率: {results['total_return_percent']:.2f}%")
        logger.info(f"   • 胜率: {results['win_rate']:.1f}%")
        logger.info(f"   • 盈亏比: {results['profit_factor']:.2f}")
        logger.info(f"   • 平均盈利: {results['avg_profit']:.2f}%")
        logger.info(f"   • 平均亏损: {results['avg_loss']:.2f}%")
        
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
        
        logger.info("="*60)

if __name__ == "__main__":
    strategy = SimpleEffectiveStrategy()
    results = strategy.run_simple_backtest()
    
    if results:
        logger.info("🎉 简单策略回测完成！")
        
        # 与之前版本对比
        logger.info("\n🆚 与之前版本对比:")
        logger.info("   原版: 横盘退出82.7%, 收益-6.78%")
        logger.info("   改进版: 横盘退出100.0%, 收益-8.68%") 
        logger.info(f"   简单版: 横盘退出{results['exit_reasons'].get('横盘退出', 0)/results['total_trades']*100:.1f}%, 收益{results['total_return_percent']:.2f}%")
