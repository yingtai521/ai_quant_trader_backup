import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class FixedSimpleStrategy:
    """
    修复版的简单有效策略
    修复了pandas索引错误和ATR计算问题
    """
    
    def __init__(self):
        self.symbols = ["ADAUSDT", "DOTUSDT", "AVAXUSDT", "LINKUSDT"]
        
    def calculate_atr_fixed(self, high_data, low_data, close_data, period=14):
        """修复版ATR计算 - 避免索引错误"""
        try:
            # 确保数据是列表形式
            high = high_data.tolist() if hasattr(high_data, 'tolist') else high_data
            low = low_data.tolist() if hasattr(low_data, 'tolist') else low_data
            close = close_data.tolist() if hasattr(close_data, 'tolist') else close_data
            
            if len(high) < 2:
                return 0.5  # 默认ATR值
            
            tr_values = []
            for i in range(1, len(high)):
                tr1 = high[i] - low[i]
                tr2 = abs(high[i] - close[i-1])
                tr3 = abs(low[i] - close[i-1])
                tr = max(tr1, tr2, tr3)
                tr_values.append(tr)
            
            if not tr_values:
                return 0.5
                
            # 使用简单平均而不是滚动平均
            atr = np.mean(tr_values[-period:]) if len(tr_values) >= period else np.mean(tr_values)
            return atr
            
        except Exception as e:
            logger.warning(f"ATR计算失败，使用默认值: {e}")
            return 0.5
    
    def fixed_strategy(self, data, symbol):
        """修复版的策略逻辑"""
        logger.info(f"🔧 运行修复版策略: {symbol}")
        
        trades = []
        position = None
        entry_price = 0
        entry_time = None
        take_profit = 0
        stop_loss = 0
        
        # 使用更安全的循环范围
        for i in range(50, len(data) - 1):
            try:
                current_data = data.iloc[i]
                current_price = current_data['close']
                
                # 简化的信号生成
                short_ma = data['close'].iloc[i-10:i].mean()
                long_ma = data['close'].iloc[i-30:i].mean()  # 改为30期，更稳定
                
                # 开仓逻辑
                if position is None:
                    if short_ma > long_ma * 1.002:  # 增加阈值，减少噪音
                        # 开多仓
                        position = 'long'
                        entry_price = current_price
                        entry_time = current_data['timestamp']
                        
                        # 修复ATR计算
                        atr = self.calculate_atr_fixed(
                            data['high'].iloc[i-14:i],
                            data['low'].iloc[i-14:i],
                            data['close'].iloc[i-14:i]
                        )
                        
                        take_profit = entry_price + (atr * 2.0)  # 增加为2倍ATR，让盈利奔跑
                        stop_loss = entry_price - (atr * 1.0)
                        
                        logger.info(f"📈 {symbol} 开多仓 - 价格: {entry_price:.4f}, ATR: {atr:.4f}")
                        logger.info(f"     止盈: {take_profit:.4f}, 止损: {stop_loss:.4f}")
                    
                    elif short_ma < long_ma * 0.998:  # 增加阈值
                        # 开空仓
                        position = 'short'
                        entry_price = current_price
                        entry_time = current_data['timestamp']
                        
                        atr = self.calculate_atr_fixed(
                            data['high'].iloc[i-14:i],
                            data['low'].iloc[i-14:i],
                            data['close'].iloc[i-14:i]
                        )
                        
                        take_profit = entry_price - (atr * 2.0)
                        stop_loss = entry_price + (atr * 1.0)
                        
                        logger.info(f"📉 {symbol} 开空仓 - 价格: {entry_price:.4f}, ATR: {atr:.4f}")
                        logger.info(f"     止盈: {take_profit:.4f}, 止损: {stop_loss:.4f}")
                
                # 持仓管理
                if position is not None:
                    current_time = current_data['timestamp']
                    holding_hours = (current_time - entry_time).total_seconds() / 3600
                    
                    # 计算盈亏
                    if position == 'long':
                        pnl = current_price - entry_price
                        pnl_percent = (pnl / entry_price) * 100
                        
                        # 止盈止损检查
                        if current_price >= take_profit:
                            trades.append({
                                'symbol': symbol, 'position': position,
                                'entry_price': entry_price, 'exit_price': current_price,
                                'pnl': pnl, 'pnl_percent': pnl_percent,
                                'holding_hours': holding_hours, 'exit_reason': '止盈'
                            })
                            logger.info(f"🎯 {symbol} 止盈 - 盈亏: {pnl_percent:.2f}%")
                            position = None
                        elif current_price <= stop_loss:
                            trades.append({
                                'symbol': symbol, 'position': position,
                                'entry_price': entry_price, 'exit_price': current_price,
                                'pnl': pnl, 'pnl_percent': pnl_percent,
                                'holding_hours': holding_hours, 'exit_reason': '止损'
                            })
                            logger.info(f"🛑 {symbol} 止损 - 盈亏: {pnl_percent:.2f}%")
                            position = None
                    
                    elif position == 'short':
                        pnl = entry_price - current_price
                        pnl_percent = (pnl / entry_price) * 100
                        
                        if current_price <= take_profit:
                            trades.append({
                                'symbol': symbol, 'position': position,
                                'entry_price': entry_price, 'exit_price': current_price,
                                'pnl': pnl, 'pnl_percent': pnl_percent,
                                'holding_hours': holding_hours, 'exit_reason': '止盈'
                            })
                            logger.info(f"🎯 {symbol} 止盈 - 盈亏: {pnl_percent:.2f}%")
                            position = None
                        elif current_price >= stop_loss:
                            trades.append({
                                'symbol': symbol, 'position': position,
                                'entry_price': entry_price, 'exit_price': current_price,
                                'pnl': pnl, 'pnl_percent': pnl_percent,
                                'holding_hours': holding_hours, 'exit_reason': '止损'
                            })
                            logger.info(f"🛑 {symbol} 止损 - 盈亏: {pnl_percent:.2f}%")
                            position = None
                    
                    # 横盘退出 - 只在24小时后使用（减少时间）
                    if holding_hours > 24 and position is not None:
                        pnl = current_price - entry_price if position == 'long' else entry_price - current_price
                        pnl_percent = (pnl / entry_price) * 100
                        trades.append({
                            'symbol': symbol, 'position': position,
                            'entry_price': entry_price, 'exit_price': current_price,
                            'pnl': pnl, 'pnl_percent': pnl_percent,
                            'holding_hours': holding_hours, 'exit_reason': '横盘退出'
                        })
                        logger.info(f"⏱️  {symbol} 横盘退出 - 盈亏: {pnl_percent:.2f}%")
                        position = None
                        
            except Exception as e:
                logger.error(f"❌ 处理数据时出错 {symbol} i={i}: {e}")
                continue  # 继续处理下一个数据点
        
        return trades
    
    def create_test_data(self, symbol, days=60):
        """创建测试数据"""
        np.random.seed(hash(symbol) % 10000)
        dates = pd.date_range(end=datetime.now(), periods=days*24, freq='h')
        
        # 创建更有趋势的数据
        price = 100
        prices = []
        highs = []
        lows = []
        
        # 随机趋势
        trend_direction = np.random.choice([-1, 1])
        trend_strength = np.random.uniform(0.0001, 0.001)
        
        for i in range(len(dates)):
            # 基础价格变动
            trend = trend_direction * trend_strength
            noise = np.random.normal(0, 0.005)  # 0.5%的噪音
            change = trend + noise
            price *= (1 + change)
            
            # 限制价格范围
            if price > 150 or price < 70:
                price = 100  # 重置
                trend_direction = -trend_direction  # 反转趋势
            
            prices.append(price)
            highs.append(price * (1 + np.random.uniform(0, 0.01)))
            lows.append(price * (1 - np.random.uniform(0, 0.01)))
        
        return pd.DataFrame({
            'timestamp': dates,
            'close': prices,
            'high': highs,
            'low': lows
        })
    
    def run_fixed_backtest(self):
        """运行修复版回测"""
        logger.info("🚀 开始修复版策略回测")
        
        all_trades = []
        for symbol in self.symbols:
            logger.info(f"📊 测试 {symbol}...")
            data = self.create_test_data(symbol, days=90)
            trades = self.fixed_strategy(data, symbol)
            all_trades.extend(trades)
            
            if trades:
                logger.info(f"✅ {symbol} 完成 {len(trades)} 笔交易")
            else:
                logger.warning(f"⚠️  {symbol} 没有交易")
        
        return self.analyze_results(all_trades)
    
    def analyze_results(self, trades):
        """分析结果"""
        if not trades:
            logger.error("❌ 没有交易数据生成")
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
        consolidation_ratio = exit_reasons.get('横盘退出', 0) / len(df) * 100
        
        results = {
            'total_trades': len(df),
            'total_return_percent': total_return,
            'win_rate': win_rate,
            'avg_profit': avg_profit,
            'avg_loss': avg_loss,
            'profit_factor': profit_factor,
            'consolidation_ratio': consolidation_ratio,
            'exit_reasons': exit_reasons.to_dict()
        }
        
        self.print_comprehensive_report(results)
        return results
    
    def print_comprehensive_report(self, results):
        """打印完整报告"""
        logger.info("\n" + "="*70)
        logger.info("🏆 修复版简单有效策略 - 完整回测报告")
        logger.info("="*70)
        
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
        
        # 详细性能评估
        logger.info(f"💡 性能分析:")
        if results['total_return_percent'] > 10:
            logger.info(f"   ✅ 收益优秀: {results['total_return_percent']:.2f}%")
        elif results['total_return_percent'] > 0:
            logger.info(f"   ⚠️  收益一般: {results['total_return_percent']:.2f}%")
        else:
            logger.info(f"   ❌ 收益为负: {results['total_return_percent']:.2f}%")
            
        if results['profit_factor'] > 2.0:
            logger.info(f"   ✅ 盈亏比优秀: {results['profit_factor']:.2f}")
        elif results['profit_factor'] > 1.2:
            logger.info(f"   ⚠️  盈亏比一般: {results['profit_factor']:.2f}")
        else:
            logger.info(f"   ❌ 盈亏比较差: {results['profit_factor']:.2f}")
            
        if results['consolidation_ratio'] < 10:
            logger.info(f"   ✅ 横盘退出比例合理: {results['consolidation_ratio']:.1f}%")
        elif results['consolidation_ratio'] < 30:
            logger.info(f"   ⚠️  横盘退出比例偏高: {results['consolidation_ratio']:.1f}%")
        else:
            logger.info(f"   ❌ 横盘退出比例过高: {results['consolidation_ratio']:.1f}%")
        
        logger.info("="*70)

if __name__ == "__main__":
    # 运行修复版策略
    strategy = FixedSimpleStrategy()
    results = strategy.run_fixed_backtest()
    
    if results:
        logger.info("🎉 修复版策略回测完成！")
        
        # 与历史版本对比
        logger.info("\n🆚 历史版本对比总结:")
        logger.info("   版本        | 横盘退出比例 | 总收益率 | 盈亏比 | 胜率")
        logger.info("   -----------|-------------|----------|--------|------")
        logger.info("   原版        |    82.7%    |  -6.78%  |  1.11  | 47.1%")
        logger.info("   改进版      |    100.0%   |  -8.68%  |  0.99  | 50.1%")
        logger.info(f"   修复版      |    {results['consolidation_ratio']:.1f}%    |  {results['total_return_percent']:.2f}%  |  {results['profit_factor']:.2f}  | {results['win_rate']:.1f}%")
        
        # 改进总结
        logger.info(f"\n📈 修复成果:")
        if results['consolidation_ratio'] < 30:
            logger.info(f"   ✅ 成功降低横盘退出比例: 100% → {results['consolidation_ratio']:.1f}%")
        if results['total_return_percent'] > -8.68:
            logger.info(f"   ✅ 改善收益率: -8.68% → {results['total_return_percent']:.2f}%")
        if results['profit_factor'] > 0.99:
            logger.info(f"   ✅ 提升盈亏比: 0.99 → {results['profit_factor']:.2f}")
    else:
        logger.error("💥 修复版策略回测失败")
