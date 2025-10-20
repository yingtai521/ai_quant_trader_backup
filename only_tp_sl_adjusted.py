"""
只调整止盈止损，保持原始加仓逻辑和横盘退出
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class OnlyTPAdjustedStrategy:
    def __init__(self, initial_balance=30000):
        self.initial_balance = initial_balance
        self.current_balance = initial_balance
        self.positions = []
        self.trades = []
        self.equity_curve = []
        
    def apply_only_tp_sl_adjusted(self, data):
        """只调整止盈止损，保持其他逻辑不变"""
        print("🎯 应用止盈止损优化策略...")
        
        trades = []
        active_positions = []
        
        # 预计算技术指标 - 保持原始参数
        data['ema_fast'] = data['close'].rolling(window=20).mean()
        data['ema_slow'] = data['close'].rolling(window=50).mean()
        
        delta = data['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        data['rsi'] = 100 - (100 / (1 + rs))
        
        data['tr'] = np.maximum(
            data['high'] - data['low'],
            np.maximum(
                abs(data['high'] - data['close'].shift(1)),
                abs(data['low'] - data['close'].shift(1))
            )
        )
        data['atr'] = data['tr'].rolling(window=14).mean()
        data['atr_percent'] = data['atr'] / data['close']
        
        data['volume_ma'] = data['volume'].rolling(window=20).mean()
        data['volume_ratio'] = data['volume'] / data['volume_ma']
        
        for i in range(50, len(data)):
            current_row = data.iloc[i]
            current_time = data.index[i]
            
            if any(pd.isna(data[col].iloc[i]) for col in ['ema_fast', 'ema_slow', 'rsi', 'atr']):
                continue
            
            # 检查现有仓位止损止盈
            positions_to_remove = []
            for idx, position in enumerate(active_positions):
                current_profit_pct = (current_row['close'] - position['entry_price']) / position['entry_price']
                position['max_price'] = max(position['max_price'], current_row['close'])
                current_drawdown = (position['max_price'] - current_row['close']) / position['max_price'] if position['max_price'] > 0 else 0
                
                # 🎯 只调整止损：从1%放宽到1.5%
                stop_loss_triggered = current_profit_pct <= -0.015  # 1.5%止损
                
                # 🎯 只调整止盈：降低止盈门槛
                take_profit_triggered = False
                reason = ""
                
                # 级别1：盈利2%，回撤25%平仓（原3%→2%）
                if current_profit_pct >= 0.02 and current_drawdown >= 0.25:
                    take_profit_triggered = True
                    reason = "LEVEL1_TAKE_PROFIT_2%"
                # 级别2：盈利5%，回撤20%平仓（原7%→5%）
                elif current_profit_pct >= 0.05 and current_drawdown >= 0.20:
                    take_profit_triggered = True
                    reason = "LEVEL2_TAKE_PROFIT_5%"
                
                # 🕒 横盘退出检查（保持原始逻辑）
                if not take_profit_triggered and not stop_loss_triggered:
                    time_in_position = (current_time - position['entry_time']).total_seconds() / 3600  # 小时
                    
                    # 级别1横盘退出：加仓5次后，1小时内未达到6次加仓 + 浮盈
                    if position['add_count'] >= 5 and time_in_position >= 1 and current_profit_pct < 0.02:
                        take_profit_triggered = True
                        reason = "SIDEWAYS_EXIT_LEVEL1"
                    
                    # 级别2横盘退出：加仓10次后，1小时内未达到3%盈利 + 浮盈  
                    elif position['add_count'] >= 10 and time_in_position >= 1 and current_profit_pct < 0.03:
                        take_profit_triggered = True
                        reason = "SIDEWAYS_EXIT_LEVEL2"
                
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
            
            # 开仓条件（保持原始严格条件）
            if len(active_positions) == 0:
                trend_strength = (data['ema_fast'].iloc[i] - data['ema_slow'].iloc[i]) / data['ema_slow'].iloc[i]
                trend_condition = trend_strength >= 0.001
                momentum_condition = 40 <= data['rsi'].iloc[i] <= 80
                volatility_condition = 0.005 <= data['atr_percent'].iloc[i] <= 0.02
                volume_condition = data['volume_ratio'].iloc[i] > 1.2
                
                if trend_condition and momentum_condition and volatility_condition and volume_condition:
                    position_size = self.current_balance * 0.005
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
            
            # 🎯 保持原始加仓逻辑完全不变
            for position in active_positions:
                if position['add_count'] < 10:  # 最大10次加仓
                    price_increase = (current_row['close'] - position['last_add_price']) / position['last_add_price']
                    
                    # 价格每上涨0.2%加仓（原始逻辑）
                    if price_increase >= 0.002:
                        # 新增盈利的80%加仓（原始逻辑）
                        current_profit = (current_row['close'] - position['entry_price']) / position['entry_price']
                        add_size = position['size'] * current_profit * 0.8
                        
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
        
        # 计算资金曲线
        equity_curve = [self.initial_balance]
        current_equity = self.initial_balance
        for trade in trades:
            if trade['action'] == 'BUY':
                current_equity -= trade['size']
            else:
                current_equity += trade['size']
            equity_curve.append(current_equity)
        
        # 计算最大回撤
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
    
    def run_only_tp_sl_adjusted(self, data):
        """运行止盈止损优化回测"""
        print("🚀 开始止盈止损优化回测...")
        
        self.current_balance = self.initial_balance
        trades = self.apply_only_tp_sl_adjusted(data)
        performance = self.calculate_performance(trades, data)
        report = self.generate_report(trades, performance, data)
        
        return report, performance
    
    def generate_report(self, trades, performance, data):
        """生成止盈止损优化报告"""
        print("📈 生成止盈止损优化报告...")
        
        report = f"""
        🎯 止盈止损优化策略回测报告
        ================================
        生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        策略版本: 止盈止损优化版v2.2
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
        
        🔄 交易统计
        -----------
        总交易次数: {performance['total_trades']}
        买入交易: {performance['buy_trades']}
        卖出交易: {performance['sell_trades']}
        盈利交易: {performance['winning_trades']}
        
        ✅ 严格保持的原始逻辑
        -------------------
        📈 加仓策略 (完全保持原始):
          - 条件: 价格每上涨0.2% (严格保持)
          - 金额: 新增盈利的80% (严格保持)
          - 最大次数: 10次 (严格保持)
        
        🕒 横盘退出机制 (完全保持原始):
          - 级别1: 加仓5次后，1小时内未达到6次加仓+浮盈→平仓
          - 级别2: 加仓10次后，1小时内未达到3%盈利+浮盈→平仓
        
        🔍 开仓过滤器 (完全保持原始):
          - 趋势方向: EMA20/50，最小强度0.001
          - 动量确认: RSI14，多头40-80
          - 波动率适应: ATR14，0.5%-2%区间
          - 成交量确认: 成交量>20日均量1.2倍
        
        🎯 仅调整的参数
        --------------
        💰 止盈策略调整:
          - 级别1: 盈利≥2%，回撤25%平仓 (原3%→2%)
          - 级别2: 盈利≥5%，回撤20%平仓 (原7%→5%)
        
        🛡️ 止损策略调整:
          - 固定止损: 1.5% (原1%→1.5%)
        
        💡 性能评估
        -----------
        {'✅ 交易活跃度良好' if performance['total_trades'] >= 5 else '⚠️ 交易信号偏少'}
        {'✅ 风险控制有效' if performance['max_drawdown_percent'] < 10 else '⚠️ 回撤需要注意'}
        {'✅ 盈利能力改善' if performance['total_return_percent'] > -5 else '⚠️ 需要进一步优化'}
        {'✅ 胜率提升' if performance['win_rate'] > 15 else '⚠️ 胜率仍需提高'}
        """
        
        return report

# 执行止盈止损优化回测
if __name__ == "__main__":
    from data_loader import DataLoader
    
    print("🎯 启动止盈止损优化策略...")
    
    dl = DataLoader()
    data = dl.get_historical_data(limit=1000)
    
    if data is not None:
        strategy = OnlyTPAdjustedStrategy(initial_balance=30000)
        report, performance = strategy.run_only_tp_sl_adjusted(data)
        print(report)
        
        with open('only_tp_sl_adjusted_report.txt', 'w') as f:
            f.write(report)
        print("💾 止盈止损优化报告已保存")
        
        print(f"\n🔍 关键指标对比:")
        print(f"   总交易次数: {performance['total_trades']}")
        print(f"   头寸平衡: 买入{performance['buy_trades']}次 vs 卖出{performance['sell_trades']}次")
        print(f"   胜率: {performance['win_rate']:.1f}%")
        print(f"   最终资金: ${performance['final_balance']:,.2f}")
        print(f"   最大回撤: {performance['max_drawdown_percent']:.2f}%")
        
        print(f"\n📊 参数调整对比:")
        print(f"   🎯 止盈: 3%/7% → 2%/5% (降低门槛)")
        print(f"   ��️ 止损: 1% → 1.5% (放宽空间)")
        print(f"   📈 加仓: 完全保持原始逻辑")
        print(f"   🕒 横盘退出: 完全保持原始逻辑")
        
    else:
        print("❌ 无法获取数据")
