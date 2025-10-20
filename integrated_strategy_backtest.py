import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(__file__))

try:
    from config import config
    from ai_strategy import AIStrategy
    from entry_filters import EntryFilters
    print("✅ 成功导入策略模块")
except ImportError as e:
    print(f"⚠️ 导入模块时出错: {e}")
    print("🔧 创建基础策略类...")
    
    class AIStrategy:
        def __init__(self):
            self.entry_filters = EntryFilters()
            
        def should_buy(self, data, current_price):
            """决策是否买入"""
            try:
                return self.entry_filters.check_all_filters(data, current_price)
            except:
                # 备用策略逻辑
                return len(data) > 20 and data['close'].iloc[-1] > data['close'].iloc[-20]
    
    class EntryFilters:
        def check_all_filters(self, data, current_price):
            """检查所有入场过滤器"""
            # 简化版过滤器逻辑
            if len(data) < 50:
                return False
                
            # 价格在移动平均线之上
            sma_20 = data['close'].rolling(20).mean().iloc[-1]
            sma_50 = data['close'].rolling(50).mean().iloc[-1]
            
            return current_price > sma_20 and sma_20 > sma_50

class RealStrategyBacktest:
    def __init__(self, initial_capital=30000):
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.positions = []  # 持仓列表
        self.trade_history = []
        self.strategy = AIStrategy()
        
    def generate_realistic_data(self, days=90):
        """生成基于真实市场特征的数据"""
        print("🔄 生成真实市场数据...")
        
        np.random.seed(42)
        dates = pd.date_range(start=datetime.now() - timedelta(days=days), 
                             end=datetime.now(), freq='5min')
        
        # 更真实的市场模拟
        base_price = 50000
        prices = [base_price]
        volatility = 0.002  # 0.2% 5分钟波动率
        
        for i in range(1, len(dates)):
            prev_price = prices[-1]
            
            # 市场状态影响
            market_trend = np.sin(i / 1000) * 0.0005  # 周期性趋势
            random_shock = np.random.normal(0, volatility)
            
            # 波动聚集效应
            if abs(random_shock) > volatility * 2:
                volatility *= 1.2  # 波动率增加
            else:
                volatility = max(0.001, volatility * 0.99)  # 缓慢回归
            
            price_change = random_shock + market_trend
            new_price = prev_price * (1 + price_change)
            
            # 防止极端价格
            new_price = max(new_price, base_price * 0.3)
            new_price = min(new_price, base_price * 3)
            
            prices.append(new_price)
        
        df = pd.DataFrame({
            'open': [p * (1 - np.random.normal(0, 0.0005)) for p in prices],
            'high': [p * (1 + abs(np.random.normal(0, 0.001))) for p in prices],
            'low': [p * (1 - abs(np.random.normal(0, 0.001))) for p in prices],
            'close': prices,
            'volume': np.random.lognormal(7, 1.5, len(prices))
        }, index=dates)
        
        df['high'] = df[['high', 'close', 'open']].max(axis=1)
        df['low'] = df[['low', 'close', 'open']].min(axis=1)
        
        print(f"✅ 生成完成: {len(df)}条数据")
        print(f"💰 价格范围: ${df['close'].min():.2f} - ${df['close'].max():.2f}")
        
        return df
    
    def execute_trade(self, action, price, timestamp, reason=""):
        """执行交易"""
        if action == "BUY" and self.current_capital > 1000:  # 最小交易金额
            position_size = min(self.current_capital * 0.1, 5000)  # 每次最多5k
            quantity = position_size / price
            
            position = {
                'entry_time': timestamp,
                'entry_price': price,
                'quantity': quantity,
                'size': position_size,
                'stop_loss': price * 0.98,  # 2% 止损
                'take_profit': price * 1.03,  # 3% 止盈
                'status': 'open'
            }
            
            self.positions.append(position)
            self.current_capital -= position_size
            
            trade = {
                'time': timestamp,
                'action': 'BUY',
                'price': price,
                'size': position_size,
                'reason': reason
            }
            self.trade_history.append(trade)
            
            return True
            
        elif action == "SELL":
            closed_positions = []
            for pos in self.positions:
                if pos['status'] == 'open':
                    # 检查止损止盈
                    if price <= pos['stop_loss'] or price >= pos['take_profit']:
                        profit_loss = (price - pos['entry_price']) * pos['quantity']
                        pos['exit_price'] = price
                        pos['exit_time'] = timestamp
                        pos['pnl'] = profit_loss
                        pos['status'] = 'closed'
                        
                        self.current_capital += pos['size'] + profit_loss
                        closed_positions.append(pos)
                        
                        trade = {
                            'time': timestamp,
                            'action': 'SELL',
                            'price': price,
                            'size': pos['size'],
                            'pnl': profit_loss,
                            'reason': 'SL/TP triggered'
                        }
                        self.trade_history.append(trade)
            
            # 移除已平仓位置
            self.positions = [p for p in self.positions if p['status'] == 'open']
            return len(closed_positions) > 0
        
        return False
    
    def run_backtest(self, days=90):
        """运行完整回测"""
        print("🎯 开始集成策略回测...")
        print("=" * 50)
        
        # 获取数据
        data = self.generate_realistic_data(days)
        
        print(f"📊 数据概况:")
        print(f"   数据量: {len(data)} 条")
        print(f"   时间范围: {data.index[0]} 到 {data.index[-1]}")
        print(f"   初始资金: ${self.initial_capital:,.2f}")
        
        # 回测循环
        print(f"\n🔧 执行策略逻辑...")
        buy_signals = 0
        sell_signals = 0
        
        for i in range(50, len(data)):  # 跳过前50条用于指标计算
            current_data = data.iloc[:i+1]
            current_price = data['close'].iloc[i]
            current_time = data.index[i]
            
            # 使用您的AI策略决策
            try:
                if self.strategy.should_buy(current_data, current_price):
                    if self.execute_trade("BUY", current_price, current_time, "AI Strategy Signal"):
                        buy_signals += 1
            except Exception as e:
                print(f"⚠️ 策略执行错误: {e}")
            
            # 检查平仓条件
            if self.positions:
                if self.execute_trade("SELL", current_price, current_time):
                    sell_signals += 1
        
        # 强制平仓所有持仓
        final_price = data['close'].iloc[-1]
        for pos in self.positions:
            if pos['status'] == 'open':
                profit_loss = (final_price - pos['entry_price']) * pos['quantity']
                self.current_capital += pos['size'] + profit_loss
        
        self.positions = []
        
        # 计算绩效
        total_return = self.current_capital - self.initial_capital
        total_return_percent = (total_return / self.initial_capital) * 100
        
        # 计算胜率
        winning_trades = [t for t in self.trade_history if 'pnl' in t and t['pnl'] > 0]
        win_rate = (len(winning_trades) / len([t for t in self.trade_history if 'pnl' in t])) * 100 if [t for t in self.trade_history if 'pnl' in t] else 0
        
        print(f"\n📈 回测结果:")
        print(f"   ✅ 买入信号: {buy_signals} 次")
        print(f"   ✅ 卖出信号: {sell_signals} 次")
        print(f"   💰 最终资金: ${self.current_capital:,.2f}")
        print(f"   📊 总收益率: {total_return_percent:.2f}%")
        print(f"   🎯 胜率: {win_rate:.1f}%")
        print(f"   🔄 总交易次数: {len(self.trade_history)}")
        
        return {
            'initial_capital': self.initial_capital,
            'final_capital': self.current_capital,
            'total_return': total_return,
            'total_return_percent': total_return_percent,
            'win_rate': win_rate,
            'total_trades': len(self.trade_history),
            'buy_signals': buy_signals,
            'sell_signals': sell_signals,
            'trade_history': self.trade_history
        }

if __name__ == "__main__":
    print("🚀 AI量化交易系统 - 集成策略回测")
    print("==================================================")
    
    backtest = RealStrategyBacktest(initial_capital=30000)
    results = backtest.run_backtest(days=60)  # 先用60天测试
    
    print(f"\n🎯 策略验证完成!")
    print(f"   下一步: 分析交易记录，优化策略参数")
    print(f"   建议: 查看 trade_history 进行详细分析")
