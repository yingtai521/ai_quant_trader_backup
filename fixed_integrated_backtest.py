import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os

sys.path.append(os.path.dirname(__file__))

print("🔧 正在导入策略模块...")

# 先检查并修复配置
try:
    from config import config
    print("✅ 使用原始config")
except:
    try:
        import config
        print("✅ 使用config模块")
    except:
        print("⚠️ 创建临时配置")
        class TempConfig:
            TRADE_CONFIG = {
                'initial_capital': 30000,
                'max_position_size': 5000,
                'stop_loss_pct': 0.02,
                'take_profit_pct': 0.03,
                'max_open_positions': 5
            }
        config = TempConfig()

# 导入策略模块
try:
    from ai_strategy import AIStrategy
    print("✅ 成功导入 AIStrategy")
except Exception as e:
    print(f"❌ 导入 AIStrategy 失败: {e}")
    print("🔧 创建模拟 AIStrategy...")
    
    class AIStrategy:
        def __init__(self):
            self.name = "模拟策略"
            
        def should_buy(self, data, current_price):
            """更保守的买入策略"""
            if len(data) < 100:
                return False
                
            # 使用多个技术指标
            sma_20 = data['close'].rolling(20).mean().iloc[-1]
            sma_50 = data['close'].rolling(50).mean().iloc[-1]
            rsi = self.calculate_rsi(data['close'], 14)
            
            # 保守条件：价格在均线之上且RSI不过热
            price_above_ma = current_price > sma_20 > sma_50
            rsi_ok = rsi < 65  # RSI不超过65
            
            return price_above_ma and rsi_ok
            
        def calculate_rsi(self, prices, period=14):
            """计算RSI指标"""
            if len(prices) < period + 1:
                return 50
                
            delta = prices.diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            return rsi.iloc[-1] if not pd.isna(rsi.iloc[-1]) else 50

try:
    from entry_filters import EntryFilters
    print("✅ 成功导入 EntryFilters")
except Exception as e:
    print(f"❌ 导入 EntryFilters 失败: {e}")
    print("🔧 创建模拟 EntryFilters...")
    
    class EntryFilters:
        def check_all_filters(self, data, current_price):
            """保守的入场过滤器"""
            if len(data) < 50:
                return False
                
            # 波动率过滤器
            volatility = data['close'].pct_change().std()
            if volatility > 0.05:  # 波动率过高
                return False
                
            # 趋势确认
            sma_10 = data['close'].rolling(10).mean().iloc[-1]
            sma_30 = data['close'].rolling(30).mean().iloc[-1]
            
            return current_price > sma_10 > sma_30

class RealisticBacktest:
    def __init__(self, initial_capital=30000):
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.positions = []
        self.trade_history = []
        self.strategy = AIStrategy()
        self.entry_filters = EntryFilters()
        self.daily_trade_limit = 10  # 每日交易限制
        
    def generate_market_data(self, days=60):
        """生成更真实的市场数据"""
        print("📊 生成真实市场数据...")
        
        np.random.seed(42)
        dates = pd.date_range(start=datetime.now() - timedelta(days=days), 
                             end=datetime.now(), freq='5min')
        
        # 基于真实BTC特征
        base_price = 50000
        prices = [base_price]
        volatility = 0.0015
        
        for i in range(1, len(dates)):
            prev_price = prices[-1]
            
            # 市场机制
            trend = np.sin(i / 2000) * 0.0002  # 长期趋势
            noise = np.random.normal(0, volatility)
            
            # 周末效应
            is_weekend = dates[i].weekday() >= 5
            if is_weekend:
                volatility_multiplier = 0.7  # 周末波动较低
            else:
                volatility_multiplier = 1.0
                
            price_change = (trend + noise) * volatility_multiplier
            new_price = prev_price * (1 + price_change)
            
            # 合理价格范围
            new_price = max(new_price, base_price * 0.5)
            new_price = min(new_price, base_price * 2.0)
            
            prices.append(new_price)
        
        df = pd.DataFrame({
            'open': [p * (1 - np.random.normal(0, 0.0003)) for p in prices],
            'high': [p * (1 + abs(np.random.normal(0, 0.0008))) for p in prices],
            'low': [p * (1 - abs(np.random.normal(0, 0.0008))) for p in prices],
            'close': prices,
            'volume': np.random.lognormal(6, 1.2, len(prices))
        }, index=dates)
        
        # 确保价格合理性
        df['high'] = df[['high', 'close', 'open']].max(axis=1)
        df['low'] = df[['low', 'close', 'open']].min(axis=1)
        
        print(f"✅ 数据生成完成: {len(df)}条记录")
        print(f"💰 价格区间: ${df['close'].min():.2f} - ${df['close'].max():.2f}")
        print(f"📈 年化波动率: {df['close'].pct_change().std() * np.sqrt(365*24*12) * 100:.1f}%")
        
        return df
    
    def should_enter_trade(self, data, current_price, current_time):
        """综合交易决策"""
        # 检查每日交易限制
        today_trades = len([t for t in self.trade_history 
                          if t['time'].date() == current_time.date()])
        if today_trades >= self.daily_trade_limit:
            return False, "每日交易限制"
            
        # 检查持仓数量限制
        if len(self.positions) >= 5:
            return False, "持仓数量限制"
            
        # 使用AI策略决策
        try:
            strategy_signal = self.strategy.should_buy(data, current_price)
        except:
            strategy_signal = False
            
        # 使用入场过滤器
        try:
            filter_pass = self.entry_filters.check_all_filters(data, current_price)
        except:
            filter_pass = False
            
        if strategy_signal and filter_pass:
            return True, "AI策略信号"
        else:
            return False, f"策略:{strategy_signal}, 过滤器:{filter_pass}"
    
    def execute_trade(self, action, price, timestamp, reason=""):
        """执行交易"""
        if action == "BUY" and self.current_capital > 1000:
            position_size = min(self.current_capital * 0.08, 3000)  # 更保守的头寸
            quantity = position_size / price
            
            position = {
                'entry_time': timestamp,
                'entry_price': price,
                'quantity': quantity,
                'size': position_size,
                'stop_loss': price * 0.98,
                'take_profit': price * 1.025,  # 更保守的止盈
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
                            'reason': '止损/止盈触发'
                        }
                        self.trade_history.append(trade)
            
            self.positions = [p for p in self.positions if p['status'] == 'open']
            return len(closed_positions) > 0
        
        return False
    
    def run_backtest(self, days=60):
        """运行回测"""
        print("🚀 开始真实策略回测...")
        print("=" * 50)
        
        data = self.generate_market_data(days)
        
        print(f"📈 回测参数:")
        print(f"   初始资金: ${self.initial_capital:,.2f}")
        print(f"   数据周期: {days}天")
        print(f"   K线数量: {len(data)}条")
        print(f"   每日交易限制: {self.daily_trade_limit}次")
        
        buy_signals = 0
        executed_buys = 0
        
        for i in range(100, len(data)):  # 跳过前100条用于指标计算
            current_data = data.iloc[:i+1]
            current_price = data['close'].iloc[i]
            current_time = data.index[i]
            
            # 决策是否入场
            should_buy, reason = self.should_enter_trade(current_data, current_price, current_time)
            
            if should_buy:
                buy_signals += 1
                if self.execute_trade("BUY", current_price, current_time, reason):
                    executed_buys += 1
            
            # 检查平仓
            if self.positions:
                self.execute_trade("SELL", current_price, current_time)
        
        # 最终平仓
        final_price = data['close'].iloc[-1]
        for pos in self.positions:
            if pos['status'] == 'open':
                profit_loss = (final_price - pos['entry_price']) * pos['quantity']
                self.current_capital += pos['size'] + profit_loss
        
        # 计算绩效
        total_return = self.current_capital - self.initial_capital
        total_return_percent = (total_return / self.initial_capital) * 100
        
        winning_trades = [t for t in self.trade_history if 'pnl' in t and t['pnl'] > 0]
        total_closed_trades = len([t for t in self.trade_history if 'pnl' in t])
        win_rate = (len(winning_trades) / total_closed_trades) * 100 if total_closed_trades > 0 else 0
        
        print(f"\n📊 回测结果:")
        print(f"   📈 总收益率: {total_return_percent:.2f}%")
        print(f"   💰 最终资金: ${self.current_capital:,.2f}")
        print(f"   🎯 胜率: {win_rate:.1f}%")
        print(f"   🔄 总交易: {len(self.trade_history)}次")
        print(f"   📡 买入信号: {buy_signals}次")
        print(f"   ✅ 执行买入: {executed_buys}次")
        print(f"   📦 最终持仓: {len(self.positions)}个")
        
        # 交易质量分析
        if total_closed_trades > 0:
            avg_profit = sum(t['pnl'] for t in winning_trades) / len(winning_trades) if winning_trades else 0
            losing_trades = [t for t in self.trade_history if 'pnl' in t and t['pnl'] <= 0]
            avg_loss = sum(t['pnl'] for t in losing_trades) / len(losing_trades) if losing_trades else 0
            
            print(f"   💹 平均盈利: ${avg_profit:.2f}")
            print(f"   📉 平均亏损: ${avg_loss:.2f}")
            print(f"   ⚖️ 盈亏比: {abs(avg_profit/avg_loss):.2f}" if avg_loss != 0 else "   ⚖️ 盈亏比: N/A")
        
        return {
            'initial_capital': self.initial_capital,
            'final_capital': self.current_capital,
            'total_return_percent': total_return_percent,
            'win_rate': win_rate,
            'total_trades': len(self.trade_history),
            'trade_history': self.trade_history
        }

if __name__ == "__main__":
    print("🎯 AI量化交易系统 - 修复版集成回测")
    print("==================================================")
    
    backtest = RealisticBacktest(initial_capital=30000)
    results = backtest.run_backtest(days=60)
    
    print(f"\n💡 策略评估:")
    if results['total_return_percent'] > 20:
        print("   ✅ 策略表现: 优秀")
    elif results['total_return_percent'] > 0:
        print("   ⚠️ 策略表现: 一般")
    else:
        print("   ❌ 策略表现: 需要优化")
        
    print(f"\n🎯 下一步:")
    print("   1. 分析交易记录优化参数")
    print("   2. 在更长周期测试稳定性")
    print("   3. 考虑实盘小资金测试")
