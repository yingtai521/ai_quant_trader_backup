#!/usr/bin/env python3
"""
使用Binance真实数据的AI量化回测系统
Binance在全球范围内的可访问性更好
"""

import ccxt
import pandas as pd
import numpy as np
import time
from datetime import datetime, timedelta
import logging

logging.basicConfig(level=logging.INFO, format='%(message)s')

class BinanceRealBacktest:
    def __init__(self, initial_balance=30000):
        self.initial_balance = initial_balance
        self.balance = initial_balance
        self.trades = []
        self.current_trade = None
        
        # 初始化Binance连接（不需要API密钥即可获取市场数据）
        try:
            self.exchange = ccxt.binance({
                'enableRateLimit': True,
                'timeout': 30000,
                'sandbox': False,
            })
            print("✅ Binance交易所连接成功")
        except Exception as e:
            print(f"❌ Binance连接失败: {e}")
            self.exchange = None
    
    def fetch_real_binance_data(self, symbol='BTC/USDT', timeframe='1h', limit=500):
        """从Binance获取真实历史数据"""
        if not self.exchange:
            print("❌ 无法获取数据：交易所未连接")
            return None
        
        print(f"📊 正在从Binance获取真实历史数据: {symbol} {timeframe}")
        
        try:
            # 加载市场数据
            self.exchange.load_markets()
            print("✅ 市场数据加载成功")
            
            # 获取OHLCV数据
            since = self.exchange.parse8601((datetime.now() - timedelta(days=60)).isoformat())
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, since=since, limit=limit)
            
            if not ohlcv:
                print("❌ 获取的数据为空")
                return None
            
            # 转换为DataFrame
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            
            print(f"✅ 成功获取 {len(df)} 根真实K线数据")
            print(f"📅 数据时间范围: {df['timestamp'].iloc[0]} 到 {df['timestamp'].iloc[-1]}")
            print(f"💰 价格范围: ${df['close'].min():.2f} - ${df['close'].max():.2f}")
            print(f"📈 最新价格: ${df['close'].iloc[-1]:.2f}")
            
            return df
            
        except Exception as e:
            print(f"❌ 获取Binance数据失败: {e}")
            print("💡 可能的原因:")
            print("  - 网络连接问题")
            print("  - 交易所限制")
            print("  - 符号名称错误")
            return None
    
    def calculate_indicators(self, df):
        """计算技术指标"""
        # EMA趋势
        df['ema_20'] = df['close'].ewm(span=20).mean()
        df['ema_50'] = df['close'].ewm(span=50).mean()
        
        # RSI动量
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        # ATR波动率
        high_low = df['high'] - df['low']
        high_close = np.abs(df['high'] - df['close'].shift())
        low_close = np.abs(df['low'] - df['close'].shift())
        true_range = np.maximum(np.maximum(high_low, high_close), low_close)
        df['atr'] = true_range.rolling(window=14).mean()
        df['atr_pct'] = df['atr'] / df['close']
        
        return df
    
    def run_comprehensive_strategy(self, df):
        """运行完整的AI量化策略"""
        if df is None:
            print("❌ 无法执行策略：无数据")
            return
        
        print("🎯 执行AI量化策略（基于真实Binance数据）")
        print("策略配置:")
        print("  • 首仓: 0.5% | 止损: 1%")
        print("  • 加仓: 每上涨0.2% | 最大10次")
        print("  • 动态止盈: 3%+/回撤20%, 7%+/回撤25%")
        
        for i in range(50, len(df)):
            current = df.iloc[i]
            current_time = current['timestamp']
            current_price = current['close']
            
            # 检查开仓条件
            if self.current_trade is None:
                if self.check_entry_conditions(current):
                    self.open_position(current_time, current_price)
            
            # 管理现有仓位
            else:
                self.manage_position(current_time, current_price, current, i, df)
        
        # 回测结束平仓
        if self.current_trade:
            self.close_position(current_time, current_price, "回测结束")
    
    def check_entry_conditions(self, data):
        """检查开仓条件"""
        try:
            conditions = []
            
            # 趋势条件
            if pd.notna(data['ema_20']) and pd.notna(data['ema_50']):
                trend_strength = (data['ema_20'] - data['ema_50']) / data['ema_50']
                conditions.append(trend_strength > 0.001)
            
            # 动量条件
            if pd.notna(data['rsi']):
                conditions.append(40 < data['rsi'] < 80)
            
            # 波动率条件
            if pd.notna(data['atr_pct']):
                conditions.append(0.005 < data['atr_pct'] < 0.02)
            
            # 价格位置
            conditions.append(data['close'] > data['ema_20'])
            
            return sum(conditions) >= 3
        except:
            return False
    
    def open_position(self, time, price):
        """开仓"""
        position_size = self.balance * 0.005  # 0.5%首仓
        
        self.current_trade = {
            'entry_time': time,
            'entry_price': price,
            'positions': [{'price': price, 'size': position_size}],
            'highest_price': price,
            'total_invested': position_size,
            'add_count': 0,
            'status': 'active'
        }
        
        self.balance -= position_size
        print(f"📈 开仓: {time.strftime('%m-%d %H:%M')} @ ${price:.2f} | 金额: ${position_size:.2f}")
    
    def manage_position(self, current_time, current_price, current_data, index, df):
        """管理仓位"""
        trade = self.current_trade
        entry_price = trade['positions'][0]['price']
        price_increase = (current_price - entry_price) / entry_price
        
        # 更新最高价
        if current_price > trade['highest_price']:
            trade['highest_price'] = current_price
        
        # 加仓逻辑
        if (trade['add_count'] < 10 and 
            price_increase > (trade['add_count'] + 1) * 0.002 and
            price_increase < 0.02 and
            self.balance > 50):
            
            add_amount = self.balance * 0.003  # 新增资金的一部分
            trade['positions'].append({
                'price': current_price,
                'size': add_amount
            })
            trade['total_invested'] += add_amount
            trade['add_count'] += 1
            self.balance -= add_amount
            
            print(f"  ➕ 第{trade['add_count']}次加仓 @ ${current_price:.2f} | 金额: ${add_amount:.2f}")
        
        # 计算整体盈亏
        total_value = sum(pos['size'] * current_price / pos['price'] for pos in trade['positions'])
        total_invested = trade['total_invested']
        total_profit_pct = (total_value - total_invested) / total_invested
        
        # 止损检查
        if total_profit_pct < -0.01:  # 1%止损
            self.close_position(current_time, current_price, "止损")
            return
        
        # 动态止盈
        if total_profit_pct >= 0.03:  # 3%盈利
            drawdown = (trade['highest_price'] - current_price) / trade['highest_price']
            if drawdown >= 0.20:  # 回撤20%
                self.close_position(current_time, current_price, "动态止盈L1")
                return
        
        if total_profit_pct >= 0.07:  # 7%盈利
            drawdown = (trade['highest_price'] - current_price) / trade['highest_price']
            if drawdown >= 0.25:  # 回撤25%
                self.close_position(current_time, current_price, "动态止盈L2")
                return
    
    def close_position(self, time, price, reason):
        """平仓"""
        trade = self.current_trade
        total_invested = trade['total_invested']
        current_value = sum(pos['size'] * price / pos['price'] for pos in trade['positions'])
        profit = current_value - total_invested
        profit_pct = (profit / total_invested) * 100
        
        self.balance += current_value
        
        trade_record = {
            'entry_time': trade['entry_time'],
            'exit_time': time,
            'entry_price': trade['entry_price'],
            'exit_price': price,
            'total_invested': total_invested,
            'final_value': current_value,
            'profit': profit,
            'profit_pct': profit_pct,
            'add_count': trade['add_count'],
            'reason': reason
        }
        
        self.trades.append(trade_record)
        
        profit_sign = "+" if profit >= 0 else ""
        print(f"📊 平仓: {time.strftime('%m-%d %H:%M')} | "
              f"加仓: {trade['add_count']}次 | "
              f"盈亏: {profit_sign}{profit_pct:+.2f}% | "
              f"原因: {reason}")
        
        self.current_trade = None
    
    def generate_detailed_report(self):
        """生成详细回测报告"""
        if not self.trades:
            print("❌ 无交易执行")
            return
        
        print("\n" + "="*70)
        print("📊 Binance真实数据回测报告")
        print("="*70)
        
        total_trades = len(self.trades)
        winning_trades = [t for t in self.trades if t['profit'] > 0]
        losing_trades = [t for t in self.trades if t['profit'] <= 0]
        
        total_profit = sum(t['profit'] for t in self.trades)
        total_return_pct = (self.balance - self.initial_balance) / self.initial_balance * 100
        
        print(f"💰 初始资金: ${self.initial_balance:,.2f}")
        print(f"💰 最终资金: ${self.balance:,.2f}")
        print(f"📈 总收益率: {total_return_pct:+.2f}%")
        print(f"🔢 总交易次数: {total_trades}")
        print(f"✅ 盈利交易: {len(winning_trades)}")
        print(f"❌ 亏损交易: {len(losing_trades)}")
        
        if total_trades > 0:
            win_rate = (len(winning_trades) / total_trades) * 100
            print(f"🎯 胜率: {win_rate:.1f}%")
        
        # 加仓统计
        trades_with_adds = [t for t in self.trades if t['add_count'] > 0]
        if trades_with_adds:
            avg_add_count = np.mean([t['add_count'] for t in self.trades])
            print(f"➕ 平均加仓次数: {avg_add_count:.1f}")
            print(f"📊 有加仓的交易: {len(trades_with_adds)}")
        
        if winning_trades:
            avg_win_pct = np.mean([t['profit_pct'] for t in winning_trades])
            print(f"📈 平均盈利: {avg_win_pct:+.2f}%")
        
        if losing_trades:
            avg_loss_pct = np.mean([t['profit_pct'] for t in losing_trades])
            print(f"📉 平均亏损: {avg_loss_pct:+.2f}%")
        
        # 交易明细
        print(f"\n📋 交易明细:")
        for i, trade in enumerate(self.trades, 1):
            profit_sign = "+" if trade['profit'] >= 0 else ""
            print(f"  {i:2d}. {trade['entry_time'].strftime('%m-%d %H:%M')} → "
                  f"{trade['exit_time'].strftime('%m-%d %H:%M')} | "
                  f"加仓: {trade['add_count']}次 | "
                  f"盈亏: {profit_sign}{trade['profit_pct']:7.2f}% | "
                  f"{trade['reason']}")
        
        print("="*70)

def main():
    print("🚀 启动Binance真实数据AI量化回测")
    print("💡 使用全球可访问的Binance交易所数据")
    
    start_time = time.time()
    
    # 创建回测引擎
    backtest = BinanceRealBacktest(initial_balance=30000)
    
    # 获取真实数据
    data = backtest.fetch_real_binance_data()
    
    if data is not None:
        # 计算技术指标
        data = backtest.calculate_indicators(data)
        
        # 执行策略
        backtest.run_comprehensive_strategy(data)
        
        # 生成报告
        backtest.generate_detailed_report()
        
        end_time = time.time()
        print(f"\n⏱️  回测耗时: {end_time - start_time:.2f}秒")
        print("✅ 基于真实Binance数据的回测完成")
    else:
        print("❌ 回测失败：无法获取真实数据")
        print("💡 建议检查网络连接或尝试使用VPN")

if __name__ == "__main__":
    main()
