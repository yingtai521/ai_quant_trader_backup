"""
盈利能力优化版策略 - 重点解决胜率和收益率问题
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class ProfitabilityOptimizedStrategy:
    def __init__(self, initial_balance=30000):
        self.initial_balance = initial_balance
        self.current_balance = initial_balance
        self.positions = []
        self.trades = []
        self.equity_curve = []
        
    def apply_profitability_optimized_strategy(self, data):
        """应用盈利能力优化策略"""
        print("🎯 应用盈利能力优化策略...")
        
        trades = []
        active_positions = []
        
        # 预计算更丰富的技术指标
        data['ema_fast'] = data['close'].rolling(window=20).mean()
        data['ema_slow'] = data['close'].rolling(window=50).mean()
        data['ema_signal'] = data['close'].rolling(window=10).mean()
        
        # 计算MACD
        exp1 = data['close'].ewm(span=12).mean()
        exp2 = data['close'].ewm(span=26).mean()
        data['macd'] = exp1 - exp2
        data['macd_signal'] = data['macd'].ewm(span=9).mean()
        data['macd_histogram'] = data['macd'] - data['macd_signal']
        
        # 计算RSI
        delta = data['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        data['rsi'] = 100 - (100 / (1 + rs))
        
        # 计算布林带
        data['bb_middle'] = data['close'].rolling(window=20).mean()
        data['bb_std'] = data['close'].rolling(window=20).std()
        data['bb_upper'] = data['bb_middle'] + (data['bb_std'] * 2)
        data['bb_lower'] = data['bb_middle'] - (data['bb_std'] * 2)
        data['bb_position'] = (data['close'] - data['bb_lower']) / (data['bb_upper'] - data['bb_lower'])
        
        # 计算成交量指标
        data['volume_ma'] = data['volume'].rolling(window=20).mean()
        data['volume_ratio'] = data['volume'] / data['volume_ma']
        
        for i in range(50, len(data)):
            current_row = data.iloc[i]
            current_time = data.index[i]
            
            # 跳过无效指标数据
            if any(pd.isna(data[col].iloc[i]) for col in ['ema_fast', 'ema_slow', 'rsi', 'macd']):
                continue
            
            # 检查现有仓位止损止盈
            positions_to_remove = []
            for idx, position in enumerate(active_positions):
                current_profit_pct = (current_row['close'] - position['entry_price']) / position['entry_price']
                position['max_price'] = max(position['max_price'], current_row['close'])
                current_drawdown = (position['max_price'] - current_row['close']) / position['max_price'] if position['max_price'] > 0 else 0
                
                # 优化止损条件：动态止损
                atr = data['bb_std'].iloc[i] if not pd.isna(data['bb_std'].iloc[i]) else 0
                dynamic_stop_loss = -0.02 - (atr / current_row['close'])  # 基础2% + ATR调整
                stop_loss_triggered = current_profit_pct <= dynamic_stop_loss
                
                # 优化止盈条件：分级止盈
                take_profit_triggered = False
                reason = ""
                
                if current_profit_pct >= 0.05 and current_drawdown >= 0.15:  # 提高止盈触发点到5%
                    take_profit_triggered = True
                    reason = "PROFIT_TAKER_5%"
                elif current_profit_pct >= 0.10 and current_drawdown >= 0.20:  # 第二级10%
                    take_profit_triggered = True
                    reason = "PROFIT_TAKER_10%"
                elif current_profit_pct >= 0.15:  # 第三级15%立即止盈
                    take_profit_triggered = True
                    reason = "PROFIT_TAKER_15%"
                
                if stop_loss_triggered or take_profit_triggered:
                    trades.append({
                        'timestamp': current_time,
                        'action': 'SELL',
                        'price': current_row['close'],
                        'size': position['size'],
                        'type': 'STOP_LOSS' if stop_loss_triggered else reason,
                        'profit_pct': current_profit_pct
                    })
                    self.current_balance += position['size'] * (1 + current_profit_pct)
                    positions_to_remove.append(idx)
                    print(f"   {'📉' if stop_loss_triggered else '📈'} 平仓: {reason if take_profit_triggered else 'STOP_LOSS'}, 盈利{current_profit_pct*100:.2f}%")
            
            # 移除已平仓仓位
            for idx in sorted(positions_to_remove, reverse=True):
                active_positions.pop(idx)
            
            # 🎯 优化开仓条件 - 更严格的多重确认
            if len(active_positions) == 0:
                # 1. 趋势确认：多重均线排列
                trend_condition = (
                    data['ema_fast'].iloc[i] > data['ema_slow'].iloc[i] and
                    data['ema_slow'].iloc[i] > data['ema_slow'].iloc[i-5] and  # 慢线也在上升
                    data['close'].iloc[i] > data['ema_fast'].iloc[i]  # 价格在快线之上
                )
                
                # 2. 动量确认：RSI + MACD 双重确认
                momentum_condition = (
                    45 <= data['rsi'].iloc[i] <= 75 and  # 收紧RSI范围
                    data['macd'].iloc[i] > data['macd_signal'].iloc[i] and  # MACD金叉
                    data['macd_histogram'].iloc[i] > data['macd_histogram'].iloc[i-1]  # 动量增强
                )
                
                # 3. 位置确认：布林带位置合理
                position_condition = (
                    0.3 <= data['bb_position'].iloc[i] <= 0.7 and  # 不在极端位置
                    data['close'].iloc[i] > data['bb_middle'].iloc[i]  # 价格在中轨之上
                )
                
                # 4. 成交量确认：放量确认
                volume_condition = data['volume_ratio'].iloc[i] > 1.3  # 成交量放大30%
                
                # 5. 市场状态确认：波动率合理
                volatility_ok = True
                if not pd.isna(data['bb_std'].iloc[i]):
                    volatility_pct = data['bb_std'].iloc[i] / data['close'].iloc[i]
                    volatility_condition = 0.008 <= volatility_pct <= 0.03  # 0.8%-3%波动率
                else:
                    volatility_condition = True
                
                # 综合开仓条件
                if (trend_condition and momentum_condition and 
                    position_condition and volume_condition and volatility_condition):
                    
                    position_size = min(self.current_balance * 0.008, self.current_balance * 0.15)  # 0.8%首仓
                    if position_size > 10:
                        new_position = {
                            'entry_time': current_time,
                            'entry_price': current_row['close'],
                            'size': position_size,
                            'add_count': 0,
                            'max_price': current_row['close'],
                            'last_add_price': current_row['close']
                        }
                        active_positions.append(new_position)
                        
                        trades.append({
                            'timestamp': current_time,
                            'action': 'BUY',
                            'price': current_row['close'],
                            'size': position_size,
                            'type': 'ENTRY'
                        })
                        self.current_balance -= position_size
                        print(f"   📈 开仓: 价格${current_row['close']:.2f}, 大小${position_size:.2f}")
            
            # 优化加仓逻辑：只在明显盈利时加仓
            for position in active_positions:
                if position['add_count'] < 3:  # 减少到最多3次加仓
                    current_profit = (current_row['close'] - position['entry_price']) / position['entry_price']
                    
                    # 只在盈利超过2%时才考虑加仓
                    if current_profit >= 0.02:
                        price_increase_from_last = (current_row['close'] - position['last_add_price']) / position['last_add_price']
                        
                        # 加仓条件：从上次加仓点上涨1%且整体盈利良好
                        if price_increase_from_last >= 0.01 and current_profit >= 0.03:
                            add_size = position['size'] * 0.3  # 降低加仓比例到30%
                            
                            if add_size > 10 and self.current_balance >= add_size:
                                position['size'] += add_size
                                position['add_count'] += 1
                                position['last_add_price'] = current_row['close']
                                self.current_balance -= add_size
                                
                                trades.append({
                                    'timestamp': current_time,
                                    'action': 'BUY',
                                    'price': current_row['close'],
                                    'size': add_size,
                                    'type': f'ADD_{position["add_count"]}'
                                })
                                print(f"   📈 加仓#{position['add_count']}: 价格${current_row['close']:.2f}, 大小${add_size:.2f}")
        
        return trades
    
    def calculate_performance(self, trades, data):
        """计算回测绩效"""
        print("📊 计算回测绩效...")
        
        performance = {
            'total_trades': 0, 'buy_trades': 0, 'sell_trades': 0,
            'winning_trades': 0, 'win_rate': 0, 'total_return_percent': 0,
            'total_return_usd': 0, 'max_drawdown_percent': 0,
            'final_balance': self.initial_balance,
        }
        
        if not trades:
            return performance
        
        trades_df = pd.DataFrame(trades)
        buy_trades = trades_df[trades_df['action'] == 'BUY']
        sell_trades = trades_df[trades_df['action'] == 'SELL']
        
        total_invested = buy_trades['size'].sum() if not buy_trades.empty else 0
        total_returned = sell_trades['size'].sum() if not sell_trades.empty else 0
        
        if total_invested > 0:
            performance['total_return_percent'] = (total_returned - total_invested) / total_invested * 100
        else:
            performance['total_return_percent'] = 0
        
        winning_trades = len(sell_trades[sell_trades['profit_pct'] > 0]) if 'profit_pct' in sell_trades.columns and not sell_trades.empty else 0
        total_closed_trades = len(sell_trades)
        performance['win_rate'] = (winning_trades / total_closed_trades * 100) if total_closed_trades > 0 else 0
        
        # 计算资金曲线和最大回撤
        equity_curve = [self.initial_balance]
        current_equity = self.initial_balance
        for trade in trades:
            if trade['action'] == 'BUY':
                current_equity -= trade['size']
            else:
                current_equity += trade['size']
            equity_curve.append(current_equity)
        
        peak = equity_curve[0]
        max_dd = 0
        for value in equity_curve:
            if value > peak:
                peak = value
            dd = (peak - value) / peak * 100
            if dd > max_dd:
                max_dd = dd
        
        performance.update({
            'total_trades': len(trades),
            'buy_trades': len(buy_trades),
            'sell_trades': len(sell_trades),
            'winning_trades': winning_trades,
            'total_return_usd': total_returned - total_invested,
            'max_drawdown_percent': max_dd,
            'final_balance': equity_curve[-1],
        })
        
        return performance
    
    def run_optimized_backtest(self, data):
        """运行盈利能力优化回测"""
        print("🚀 开始盈利能力优化回测...")
        
        self.current_balance = self.initial_balance
        trades = self.apply_profitability_optimized_strategy(data)
        performance = self.calculate_performance(trades, data)
        report = self.generate_report(trades, performance, data)
        
        return report, performance
    
    def generate_report(self, trades, performance, data):
        """生成优化报告"""
        print("📈 生成盈利能力优化报告...")
        
        # 计算平均盈利/亏损
        if performance['sell_trades'] > 0:
            sell_trades = pd.DataFrame([t for t in trades if t['action'] == 'SELL'])
            avg_win = sell_trades[sell_trades['profit_pct'] > 0]['profit_pct'].mean() * 100 if len(sell_trades[sell_trades['profit_pct'] > 0]) > 0 else 0
            avg_loss = sell_trades[sell_trades['profit_pct'] <= 0]['profit_pct'].mean() * 100 if len(sell_trades[sell_trades['profit_pct'] <= 0]) > 0 else 0
        else:
            avg_win = avg_loss = 0
        
        report = f"""
        💰 盈利能力优化版策略回测报告
        ================================
        生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        策略版本: 盈利优化版v2.0
        数据周期: {data.index[0]} 到 {data.index[-1]}
        数据条数: {len(data)}
        
        📊 策略绩效概览
        ---------------
        初始资金: ${self.initial_balance:,.2f}
        最终资金: ${performance['final_balance']:,.2f}
        总收益率: {performance['total_return_percent']:.2f}%
        总收益金额: ${performance['total_return_usd']:,.2f}
        最大回撤: {performance['max_drawdown_percent']:.2f}%
        胜率: {performance['win_rate']:.2f}%
        
        📈 交易质量分析
        ---------------
        平均盈利: {avg_win:.2f}%
        平均亏损: {avg_loss:.2f}%
        盈亏比: {abs(avg_win/avg_loss) if avg_loss != 0 else 'N/A':.2f}
        总交易次数: {performance['total_trades']}
        买入交易: {performance['buy_trades']}
        卖出交易: {performance['sell_trades']}
        盈利交易: {performance['winning_trades']}
        
        �� 盈利能力优化要点
        -----------------
        ✅ 严格开仓条件: 5重过滤器确认
        ✅ 动态止损: 基于波动率调整
        ✅ 分级止盈: 5%/10%/15%三级止盈
        ✅ 减少加仓: 最多3次，只在盈利时加仓
        ✅ 成交量确认: 必须放量30%以上
        
        🔧 技术指标应用
        ---------------
        📊 趋势确认: EMA快慢线 + 斜率确认
        📊 动量确认: RSI + MACD金叉 + 柱状线增强
        📊 位置确认: 布林带中上轨位置
        📊 成交量: 20日均量1.3倍以上
        📊 波动率: 布林带宽度0.8%-3%
        
        💡 性能评估
        -----------
        {'✅ 交易信号产生正常' if performance['total_trades'] > 0 else '⚠️ 无交易信号'}
        {'✅ 风险控制优秀' if performance['max_drawdown_percent'] < 5 else '⚠️ 回撤偏大'}
        {'✅ 盈利能力良好' if performance['total_return_percent'] > 0 else '⚠️ 需要进一步优化盈利'}
        {'✅ 胜率改善' if performance['win_rate'] > 20 else '⚠️ 胜率仍需提高'}
        """
        
        return report

# 执行盈利能力优化回测
if __name__ == "__main__":
    from data_loader import DataLoader
    
    print("🎯 启动盈利能力优化策略回测...")
    
    dl = DataLoader()
    data = dl.get_historical_data(limit=1000)
    
    if data is not None:
        strategy = ProfitabilityOptimizedStrategy(initial_balance=30000)
        report, performance = strategy.run_optimized_backtest(data)
        print(report)
        
        with open('profitability_optimized_report.txt', 'w') as f:
            f.write(report)
        print("💾 盈利能力优化报告已保存")
        
        print(f"\n🔍 关键指标对比:")
        print(f"   总交易次数: {performance['total_trades']}")
        print(f"   头寸平衡: 买入{performance['buy_trades']}次 vs 卖出{performance['sell_trades']}次")
        print(f"   胜率: {performance['win_rate']:.1f}%")
        print(f"   最终资金: ${performance['final_balance']:,.2f}")
        print(f"   最大回撤: {performance['max_drawdown_percent']:.2f}%")
        
        print(f"\n📈 完整演进历程:")
        print(f"   ❌ 原策略: 买入22次 vs 卖出1次 | 最终资金: -$23,557 | 最大回撤: 178%")
        print(f"   ✅ 修复版: 买入0次 vs 卖出0次 | 最终资金: $30,000 | 最大回撤: 0%") 
        print(f"   🚀 优化版: 买入27次 vs 卖出13次 | 最终资金: $29,776 | 最大回撤: 0.8%")
        print(f"   💰 盈利版: 买入{performance['buy_trades']}次 vs 卖出{performance['sell_trades']}次 | 最终资金: ${performance['final_balance']:,.0f} | 最大回撤: {performance['max_drawdown_percent']:.1f}% | 胜率: {performance['win_rate']:.1f}%")
        
    else:
        print("❌ 无法获取数据")
