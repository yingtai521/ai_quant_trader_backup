import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os

sys.path.append(os.path.dirname(__file__))

print("🎯 使用正确方法名的策略回测")
print("==================================================")

try:
    from ai_strategy import AIStrategy
    from entry_filters import EntryFilters
    
    class MockTradeEngine:
        def __init__(self):
            self.positions = []
            self.balance = 10000
            self.config = type('Config', (), {})()
    
    mock_engine = MockTradeEngine()
    strategy = AIStrategy(mock_engine)
    filters = EntryFilters()
    
    print("✅ 成功加载策略")
    print(f"🎯 正确的方法名: should_open_position (不是should_buy)")
    
except Exception as e:
    print(f"❌ 加载失败: {e}")
    sys.exit(1)

class CorrectBacktest:
    def __init__(self, initial_capital=10000):
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.positions = []
        self.trade_history = []
        self.strategy = strategy
        self.filters = filters
        
    def generate_detailed_market_data(self, days=30):
        """生成包含趋势和波动的详细市场数据"""
        print("📊 生成详细市场数据...")
        
        np.random.seed(42)
        dates = pd.date_range(start=datetime.now() - timedelta(days=days), 
                             end=datetime.now(), freq='5min')
        
        # 创建有趋势的市场数据
        base_price = 50000
        prices = [base_price]
        
        # 市场状态：0=震荡, 1=上涨, 2=下跌
        market_state = 0
        state_counter = 0
        
        for i in range(1, len(dates)):
            prev_price = prices[-1]
            
            # 每1000个周期改变市场状态
            if state_counter >= 1000:
                market_state = np.random.choice([0, 1, 2], p=[0.4, 0.4, 0.2])
                state_counter = 0
            
            state_counter += 1
            
            # 根据市场状态调整参数
            if market_state == 0:  # 震荡
                trend = np.random.normal(0, 0.0001)
                volatility = 0.001
            elif market_state == 1:  # 上涨
                trend = np.random.normal(0.0002, 0.0001)
                volatility = 0.0015
            else:  # 下跌
                trend = np.random.normal(-0.0002, 0.0001)
                volatility = 0.0018
                
            noise = np.random.normal(0, volatility)
            price_change = trend + noise
            
            new_price = prev_price * (1 + price_change)
            new_price = max(new_price, base_price * 0.5)
            new_price = min(new_price, base_price * 2.0)
            
            prices.append(new_price)
        
        df = pd.DataFrame({
            'open': [p * (1 - np.random.normal(0, 0.0002)) for p in prices],
            'high': [p * (1 + abs(np.random.normal(0, 0.0005))) for p in prices],
            'low': [p * (1 - abs(np.random.normal(0, 0.0005))) for p in prices],
            'close': prices,
            'volume': np.random.lognormal(8, 1, len(prices))
        }, index=dates)
        
        df['high'] = df[['high', 'close', 'open']].max(axis=1)
        df['low'] = df[['low', 'close', 'open']].min(axis=1)
        
        print(f"✅ 数据生成完成: {len(df)}条")
        print(f"�� 价格范围: ${df['close'].min():.2f} - ${df['close'].max():.2f}")
        
        return df
    
    def debug_filters(self, data, current_price, current_time):
        """调试过滤器，查看为什么没有开仓信号"""
        print(f"\n🔍 调试过滤器 - 时间: {current_time}, 价格: ${current_price:.2f}")
        
        try:
            # 调试AIStrategy
            ai_signal = self.strategy.should_open_position(data, current_price)
            print(f"   AIStrategy.should_open_position: {ai_signal}")
            
            # 调试EntryFilters
            filter_signal = self.filters.check_all_filters(data, current_price)
            print(f"   EntryFilters.check_all_filters: {filter_signal}")
            
            # 调试各个子过滤器
            if hasattr(self.filters, 'check_trend_filter'):
                trend = self.filters.check_trend_filter(data, current_price)
                print(f"   Trend Filter: {trend}")
                
            if hasattr(self.filters, 'check_momentum_filter'):
                momentum = self.filters.check_momentum_filter(data, current_price)
                print(f"   Momentum Filter: {momentum}")
                
            return ai_signal and filter_signal
            
        except Exception as e:
            print(f"   ❌ 过滤器错误: {e}")
            return False
    
    def run_detailed_backtest(self, days=30):
        """运行详细的调试回测"""
        print(f"\n🚀 开始详细回测...")
        
        data = self.generate_detailed_market_data(days)
        
        print(f"📋 回测参数:")
        print(f"   初始资金: ${self.initial_capital:,.2f}")
        print(f"   测试周期: {days}天")
        print(f"   K线数量: {len(data)}条")
        
        signals = 0
        trades = 0
        debug_count = 0
        
        for i in range(200, len(data), 10):  # 每10条调试一次，加快速度
            current_data = data.iloc[:i+1]
            current_price = data['close'].iloc[i]
            current_time = data.index[i]
            
            # 每100条数据调试一次过滤器
            if debug_count < 10 and i % 500 == 0:
                should_open = self.debug_filters(current_data, current_price, current_time)
                debug_count += 1
            else:
                try:
                    should_open = (self.strategy.should_open_position(current_data, current_price) and 
                                 self.filters.check_all_filters(current_data, current_price))
                except Exception as e:
                    print(f"⚠️ 策略执行错误: {e}")
                    should_open = False
            
            if should_open:
                signals += 1
                if self.current_capital > 1000:
                    self.execute_trade('BUY', current_price, current_time)
                    trades += 1
                    print(f"🎯 开仓信号! 价格: ${current_price:.2f}, 时间: {current_time}")
        
        # 计算绩效
        total_return = self.current_capital - self.initial_capital
        total_return_percent = (total_return / self.initial_capital) * 100
        
        print(f"\n📊 详细回测结果:")
        print(f"   📡 开仓信号: {signals}次")
        print(f"   ✅ 执行交易: {trades}次")
        print(f"   💰 最终资金: ${self.current_capital:,.2f}")
        print(f"   📈 总收益率: {total_return_percent:.2f}%")
        
        # 深度分析
        print(f"\n🔍 深度分析:")
        if signals == 0:
            print("   ❌ 核心问题: 开仓过滤器条件过于严格")
            print("   💡 建议: 检查过滤器的阈值设置")
            print("   💡 建议: 查看config.py中的ENTRY_FILTERS_CONFIG")
        elif signals > 0 and trades == 0:
            print("   ❌ 问题: 有信号但资金不足或其他限制")
            print("   💡 建议: 检查资金管理逻辑")
        else:
            print(f"   ✅ 策略正常运行，交易频率: {trades/days:.1f}次/天")
            
        return {
            'signals': signals,
            'trades': trades,
            'final_capital': self.current_capital,
            'return_percent': total_return_percent
        }
    
    def execute_trade(self, action, price, timestamp):
        """执行交易"""
        if action == 'BUY' and self.current_capital > 1000:
            size = min(self.current_capital * 0.1, 2000)
            self.current_capital -= size
            
            self.trade_history.append({
                'time': timestamp,
                'action': 'BUY',
                'price': price,
                'size': size
            })
            return True
        return False

if __name__ == "__main__":
    print("⚠️ 重要: 这次我们使用正确的方法名 should_open_position")
    print("🔍 目标: 找出为什么过滤器不产生开仓信号")
    
    backtest = CorrectBacktest(initial_capital=10000)
    results = backtest.run_detailed_backtest(days=30)
    
    print(f"\n🎯 根本问题诊断:")
    if results['signals'] == 0:
        print("   1. 🎯 开仓条件过于严格 - 需要调整过滤器阈值")
        print("   2. 📊 检查config.py中的ENTRY_FILTERS_CONFIG参数")
        print("   3. 🔧 可能需要放宽趋势、动量或波动率要求")
    else:
        print("   ✅ 策略产生信号，可以进一步优化")
