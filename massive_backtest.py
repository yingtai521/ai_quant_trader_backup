
"""
大量真实数据回测获取器
专门为优化策略参数获取大量交易所历史数据
"""

import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time
import json

class MassiveBacktestData:
    def __init__(self):
        self.binance_url = "https://api.binance.com/api/v3"
        self.collected_data = []
        
    def get_large_historical_data(self, symbol='BTCUSDT', interval='1h', days=365):
        """获取大量历史数据用于回测"""
        print(f"🚀 开始获取{symbol}的{days}天{interval}历史数据...")
        
        # 计算时间范围
        end_time = int(datetime.now().timestamp() * 1000)
        start_time = int((datetime.now() - timedelta(days=days)).timestamp() * 1000)
        
        all_klines = []
        current_start = start_time
        
        # Binance API限制：每次最多1000根K线
        while current_start < end_time:
            try:
                url = f"{self.binance_url}/klines"
                params = {
                    'symbol': symbol,
                    'interval': interval,
                    'limit': 1000,
                    'startTime': current_start
                }
                
                response = requests.get(url, params=params, timeout=30)
                if response.status_code == 200:
                    klines = response.json()
                    if not klines:
                        break
                    
                    all_klines.extend(klines)
                    
                    # 更新起始时间
                    current_start = klines[-1][0] + 1
                    
                    print(f"✅ 已获取 {len(all_klines)} 根K线...")
                    
                    # 避免请求过快
                    time.sleep(0.1)
                else:
                    print(f"❌ 请求失败: {response.status_code}")
                    break
                    
            except Exception as e:
                print(f"❌ 获取数据异常: {e}")
                break
        
        # 转换为DataFrame
        if all_klines:
            df = pd.DataFrame(all_klines, columns=[
                'open_time', 'open', 'high', 'low', 'close', 'volume',
                'close_time', 'quote_asset_volume', 'number_of_trades',
                'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
            ])
            
            # 转换数据类型
            numeric_columns = ['open', 'high', 'low', 'close', 'volume']
            for col in numeric_columns:
                df[col] = pd.to_numeric(df[col])
            
            df['open_time'] = pd.to_datetime(df['open_time'], unit='ms')
            df['close_time'] = pd.to_datetime(df['close_time'], unit='ms')
            
            print(f"🎉 成功获取 {len(df)} 根K线数据")
            return df
        else:
            print("❌ 未获取到数据，生成模拟数据")
            return self.generate_massive_mock_data(days, interval)
    
    def generate_massive_mock_data(self, days=365, interval='1h'):
        """生成大量模拟数据（当真实API不可用时）"""
        print(f"📊 生成{days}天{interval}模拟数据...")
        
        if interval == '1h':
            points_per_day = 24
        elif interval == '4h':
            points_per_day = 6
        elif interval == '1d':
            points_per_day = 1
        else:
            points_per_day = 24
        
        total_points = days * points_per_day
        
        # 基于真实BTC价格行为生成数据
        np.random.seed(42)
        base_price = 50000
        prices = [base_price]
        
        for i in range(total_points - 1):
            # 真实市场特征：趋势 + 波动 + 随机冲击
            trend = 0.0001  # 轻微上涨趋势
            volatility = np.random.normal(0, 0.015)  # 1.5%波动
            random_shock = np.random.normal(0, 0.005)  # 偶尔的随机冲击
            
            price_change = trend + volatility + random_shock
            new_price = prices[-1] * (1 + price_change)
            
            # 防止价格异常
            if new_price < 1000:
                new_price = prices[-1] * 1.01
            if new_price > 1000000:
                new_price = prices[-1] * 0.99
                
            prices.append(new_price)
        
        # 创建DataFrame
        start_date = datetime.now() - timedelta(days=days)
        dates = pd.date_range(start=start_date, periods=total_points, freq=interval)
        
        df = pd.DataFrame({
            'open_time': dates,
            'open': [p * 0.999 for p in prices],
            'high': [p * 1.002 for p in prices],
            'low': [p * 0.998 for p in prices],
            'close': prices,
            'volume': np.random.lognormal(10, 1, total_points),
            'close_time': dates + pd.Timedelta(hours=1),
            'symbol': 'BTCUSDT'
        })
        
        print(f"📊 生成 {len(df)} 根模拟K线")
        return df
    
    def run_massive_backtest(self, strategy, initial_balance=10000):
        """运行大量数据回测"""
        print("🎯 开始大量数据回测...")
        
        # 获取数据（先尝试1年小时数据）
        data = self.get_large_historical_data(days=365, interval='1h')
        
        if data is None or len(data) == 0:
            print("❌ 无法获取数据，回测终止")
            return None
        
        print(f"📊 回测数据: {len(data)} 根K线")
        print(f"💰 初始资金: ${initial_balance:,.2f}")
        print("=" * 50)
        
        # 运行回测
        balance = initial_balance
        positions = []  # (entry_price, shares, entry_time)
        trades = []
        equity_curve = []
        
        prices = data['close'].tolist()
        timestamps = data['open_time'].tolist()
        
        for i, (timestamp, price) in enumerate(zip(timestamps, prices)):
            if i < 50:  # 等待足够数据
                equity_curve.append(balance)
                continue
            
            # 获取策略信号
            historical_data = prices[:i+1]
            try:
                signal_result = strategy.should_open_position(historical_data, price)
                
                if isinstance(signal_result, tuple):
                    should_buy, confidence, message = signal_result
                else:
                    should_buy = signal_result
                    confidence = 0.5
                    message = "默认信号"
                
                # 开仓逻辑 - 使用您的0.5%首仓
                if should_buy and len(positions) < 10 and balance > 100:
                    position_size = balance * 0.005  # 0.5%首仓
                    shares = position_size / price
                    positions.append((price, shares, timestamp))
                    balance -= position_size
                    trades.append(('BUY', price, position_size, timestamp, confidence))
                    
                    if len(trades) % 50 == 0:  # 每50次交易打印一次
                        print(f"✅ 第{len(trades)}次开仓: ${price:.2f}, 置信度: {confidence:.2f}")
                
                # 止损逻辑 - 使用您的1%止损
                new_positions = []
                for entry_price, shares, entry_time in positions:
                    profit_ratio = (price - entry_price) / entry_price
                    
                    if profit_ratio <= -0.01:  # 1%止损
                        balance += shares * price
                        profit_loss = shares * (price - entry_price)
                        trades.append(('SELL', price, profit_loss, timestamp, '止损'))
                        new_positions.append((entry_price, shares, entry_time))
                    else:
                        new_positions.append((entry_price, shares, entry_time))
                
                positions = new_positions
                
            except Exception as e:
                print(f"⚠️ 回测错误 at {timestamp}: {e}")
                continue
            
            # 计算当前权益
            current_equity = balance + sum(shares * price for _, shares, _ in positions)
            equity_curve.append(current_equity)
        
        # 计算最终结果
        final_equity = equity_curve[-1] if equity_curve else balance
        total_return = (final_equity - initial_balance) / initial_balance * 100
        
        # 分析交易
        buy_trades = [t for t in trades if t[0] == 'BUY']
        sell_trades = [t for t in trades if t[0] == 'SELL']
        winning_trades = [t for t in sell_trades if t[2] > 0]
        losing_trades = [t for t in sell_trades if t[2] < 0]
        
        print("=" * 50)
        print("📊 大量数据回测结果")
        print("=" * 50)
        print(f"💰 初始资金: ${initial_balance:,.2f}")
        print(f"💰 最终资金: ${final_equity:,.2f}")
        print(f"📈 总收益率: {total_return:.2f}%")
        print(f"🔄 总交易次数: {len(trades)}")
        print(f"✅ 买入交易: {len(buy_trades)}")
        print(f"🔒 卖出交易: {len(sell_trades)}")
        print(f"🎯 盈利交易: {len(winning_trades)}")
        print(f"❌ 亏损交易: {len(losing_trades)}")
        print(f"📊 胜率: {len(winning_trades)/len(sell_trades)*100:.1f}%" if sell_trades else "N/A")
        print(f"📈 平均盈利: ${np.mean([t[2] for t in winning_trades]):.2f}" if winning_trades else "N/A")
        print(f"📉 平均亏损: ${np.mean([t[2] for t in losing_trades]):.2f}" if losing_trades else "N/A")
        print("=" * 50)
        
        return {
            'final_balance': final_equity,
            'total_return': total_return,
            'total_trades': len(trades),
            'winning_trades': len(winning_trades),
            'losing_trades': len(losing_trades),
            'win_rate': len(winning_trades)/len(sell_trades)*100 if sell_trades else 0,
            'equity_curve': equity_curve,
            'trades': trades
        }

if __name__ == "__main__":
    # 测试大量数据回测
    from ai_strategy_fixed import AIStrategy
    from config import Config
    
    print("🚀 启动大量真实数据回测")
    config = Config()
    strategy = AIStrategy(config)
    backtester = MassiveBacktestData()
    
    results = backtester.run_massive_backtest(strategy)
    
    if results and results['total_trades'] > 0:
        print("🎉 大量数据回测完成!")
        print(f"💪 这次回测产生了 {results['total_trades']} 次交易")
        print("📈 现在可以基于这些数据进行参数优化了")
    else:
        print("❌ 回测未产生足够交易数据")
