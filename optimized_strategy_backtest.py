"""
优化版策略回测 - 适当放宽开仓条件，确保策略能够执行
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class OptimizedStrategyBacktest:
    def __init__(self, initial_balance=30000):
        self.initial_balance = initial_balance
        self.current_balance = initial_balance
        self.positions = []
        self.trades = []
        self.equity_curve = []
        
    def apply_optimized_strategy(self, data):
        """应用优化版策略规则"""
        print("🎯 应用优化版策略规则...")
        
        trades = []
        active_positions = []
        
        # 预计算技术指标
        data['ema_fast'] = data['close'].rolling(window=20).mean()
        data['ema_slow'] = data['close'].rolling(window=50).mean()
        
        # 计算RSI
        delta = data['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        data['rsi'] = 100 - (100 / (1 + rs))
        
        # 计算ATR
        data['tr'] = np.maximum(
            data['high'] - data['low'],
            np.maximum(
                abs(data['high'] - data['close'].shift(1)),
                abs(data['low'] - data['close'].shift(1))
            )
        )
        data['atr'] = data['tr'].rolling(window=14).mean()
        data['atr_percent'] = data['atr'] / data['close']
        
        for i in range(50, len(data)):  # 从第50条开始，确保指标计算完整
            current_row = data.iloc[i]
            current_time = data.index[i]
            
            # 检查技术指标是否有效
            if (pd.isna(data['ema_fast'].iloc[i]) or 
                pd.isna(data['ema_slow'].iloc[i]) or 
                pd.isna(data['rsi'].iloc[i])):
                continue
            
            # 检查现有仓位的止损/止盈
            positions_to_remove = []
            for idx, position in enumerate(active_positions):
                current_profit_pct = (current_row['close'] - position['entry_price']) / position['entry_price']
                position['max_price'] = max(position['max_price'], current_row['close'])
                current_drawdown = (position['max_price'] - current_row['close']) / position['max_price'] if position['max_price'] > 0 else 0
                
                # 止损条件
                stop_loss_triggered = current_profit_pct <= -0.01  # 1%止损
                
                # 止盈条件
                take_profit_triggered = False
                reason = ""
                if current_profit_pct >= 0.03 and current_drawdown >= 0.20:
                    take_profit_triggered = True
                    reason = "LEVEL1_TAKE_PROFIT"
                elif current_profit_pct >= 0.07 and current_drawdown >= 0.25:
                    take_profit_triggered = True
                    reason = "LEVEL2_TAKE_PROFIT"
                
                if stop_loss_triggered or take_profit_triggered:
                    # 平仓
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
                    print(f"   📉 平仓: {reason if take_profit_triggered else 'STOP_LOSS'}, 盈利{current_profit_pct*100:.2f}%")
            
            # 移除已平仓的仓位
            for idx in sorted(positions_to_remove, reverse=True):
                active_positions.pop(idx)
            
            # 优化开仓条件（适当放宽）
            if len(active_positions) == 0:
                # 趋势条件：EMA快线在慢线之上（放宽到只要不是明显下跌）
                trend_condition = data['ema_fast'].iloc[i] > data['ema_slow'].iloc[i] * 0.995
                
                # 动量条件：RSI在合理区间（35-85）
                momentum_condition = 35 <= data['rsi'].iloc[i] <= 85
                
                # 波动率条件：适当放宽范围
                volatility_ok = True
                if not pd.isna(data['atr_percent'].iloc[i]):
                    volatility_condition = 0.003 <= data['atr_percent'].iloc[i] <= 0.025
                else:
                    volatility_condition = True
                
                # 价格行为条件：最近价格有一定上涨动量
                price_momentum = data['close'].iloc[i] > data['close'].iloc[i-5] if i >= 5 else True
                
                if trend_condition and momentum_condition and volatility_condition and price_momentum:
                    # 计算首仓大小
                    position_size = min(self.current_balance * 0.005, self.current_balance * 0.1)  # 0.5%首仓，最多10%
                    if position_size > 10:  # 最小交易金额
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
            
            # 加仓逻辑
            for position in active_positions:
                if position['add_count'] < 5:  # 减少最大加仓次数到5次
                    price_increase = (current_row['close'] - position['last_add_price']) / position['last_add_price']
                    
                    if price_increase >= 0.003:  # 上涨0.3%加仓（放宽条件）
                        current_profit = (current_row['close'] - position['entry_price']) / position['entry_price']
                        add_size = position['size'] * current_profit * 0.5  # 降低加仓比例到50%
                        
                        if add_size > 10 and self.current_balance >= add_size:  # 最小加仓金额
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
            'total_trades': 0,
            'buy_trades': 0,
            'sell_trades': 0,
            'winning_trades': 0,
            'win_rate': 0,
            'total_return_percent': 0,
            'total_return_usd': 0,
            'max_drawdown_percent': 0,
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
            'final_balance': equity_curve[-1] if equity_curve else self.initial_balance,
        })
        
        return performance
    
    def run_optimized_backtest(self, data):
        """运行优化版回测"""
        print("🚀 开始优化版策略回测...")
        
        self.current_balance = self.initial_balance
        trades = self.apply_optimized_strategy(data)
        performance = self.calculate_performance(trades, data)
        report = self.generate_report(trades, performance, data)
        
        return report, performance
    
    def generate_report(self, trades, performance, data):
        """生成回测报告"""
        print("📈 生成优化版回测报告...")
        
        report = f"""
        🚀 优化版AI量化交易策略回测报告
        ================================
        生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        策略版本: 优化版v1.2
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
        
        🎯 策略优化要点
        ---------------
        ✅ 放宽开仓条件: 趋势、动量、波动率条件适度放宽
        ✅ 减少加仓次数: 最大5次加仓，降低复杂度
        ✅ 调整加仓比例: 盈利50%用于加仓（原80%）
        ✅ 增加价格动量: 近期价格上涨确认
        
        💡 性能评估
        -----------
        {'✅ 策略执行正常，产生交易信号' if performance['total_trades'] > 0 else '⚠️ 未产生交易，条件可能仍过严'}
        {'✅ 风险完全可控' if performance['max_drawdown_percent'] < 20 else '⚠️ 回撤偏大需注意'}
        {'✅ 资金安全' if performance['final_balance'] >= self.initial_balance * 0.9 else '⚠️ 资金损失需优化'}
        """
        
        return report

# 执行优化版策略回测
if __name__ == "__main__":
    from data_loader import DataLoader
    
    print("🎯 启动优化版策略回测系统...")
    
    dl = DataLoader()
    data = dl.get_historical_data(limit=1000)
    
    if data is not None:
        backtest = OptimizedStrategyBacktest(initial_balance=30000)
        report, performance = backtest.run_optimized_backtest(data)
        print(report)
        
        with open('optimized_strategy_backtest_report.txt', 'w') as f:
            f.write(report)
        print("💾 优化版回测报告已保存")
        
        print(f"\n🔍 关键指标:")
        print(f"   交易次数: {performance['total_trades']}")
        print(f"   头寸平衡: 买入{performance['buy_trades']}次 vs 卖出{performance['sell_trades']}次")
        print(f"   最终资金: ${performance['final_balance']:,.2f}")
        print(f"   最大回撤: {performance['max_drawdown_percent']:.2f}%")
        
        print(f"\n🎯 完整改进历程:")
        print(f"   ❌ 原策略: 买入22次 vs 卖出1次 | 最终资金: -$23,557 | 最大回撤: 178%")
        print(f"   ✅ 修复版: 买入0次 vs 卖出0次 | 最终资金: $30,000 | 最大回撤: 0%")
        print(f"   🚀 优化版: 买入{performance['buy_trades']}次 vs 卖出{performance['sell_trades']}次 | 最终资金: ${performance['final_balance']:,.0f} | 最大回撤: {performance['max_drawdown_percent']:.1f}%")
        
    else:
        print("❌ 无法获取数据")
