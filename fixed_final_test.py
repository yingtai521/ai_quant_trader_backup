import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os

sys.path.append(os.path.dirname(__file__))

print("🎯 修复版最终AI策略测试")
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
    
    print("✅ 成功加载AI策略")
    
except Exception as e:
    print(f"❌ 加载失败: {e}")
    sys.exit(1)

class FixedAIBacktest:
    def __init__(self, initial_capital=10000):
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.positions = []
        self.trade_history = []
        self.strategy = strategy
        self.filters = filters
        
    def generate_stable_data(self, days=30):
        """生成稳定的测试数据"""
        print("📊 生成稳定测试数据...")
        
        np.random.seed(42)
        dates = pd.date_range(start=datetime.now() - timedelta(days=days), 
                             end=datetime.now(), freq='5min')
        
        base_price = 50000
        prices = [base_price]
        
        # 初始化趋势变量
        trend_direction = 1
        trend_strength = 0.0002
        
        for i in range(1, len(dates)):
            prev_price = prices[-1]
            
            # 每500条改变趋势
            if i % 500 == 0:
                trend_direction = np.random.choice([-1, 1])
                trend_strength = np.random.uniform(0.0001, 0.0003)
            
            noise = np.random.normal(0, 0.001)
            price_change = trend_direction * trend_strength + noise
            
            new_price = prev_price * (1 + price_change)
            new_price = max(new_price, base_price * 0.8)
            new_price = min(new_price, base_price * 1.3)
            
            prices.append(new_price)
        
        df = pd.DataFrame({
            'open': [p * (1 - np.random.normal(0, 0.0002)) for p in prices],
            'high': [p * (1 + abs(np.random.normal(0, 0.0006))) for p in prices],
            'low': [p * (1 - abs(np.random.normal(0, 0.0006))) for p in prices],
            'close': prices,
            'volume': np.random.lognormal(7, 1, len(prices))
        }, index=dates)
        
        df['high'] = df[['high', 'close', 'open']].max(axis=1)
        df['low'] = df[['low', 'close', 'open']].min(axis=1)
        
        print(f"✅ 稳定数据生成完成: {len(df)}条")
        print(f"💰 价格范围: ${df['close'].min():.2f} - ${df['close'].max():.2f}")
        return df
    
    def run_fixed_test(self, days=30):
        """运行修复版测试"""
        print(f"\n🚀 开始修复版AI策略测试...")
        
        data = self.generate_stable_data(days)
        
        print(f"📋 测试参数:")
        print(f"   初始资金: ${self.initial_capital:,.2f}")
        print(f"   测试周期: {days}天")
        print(f"   K线数量: {len(data)}条")
        
        signals = 0
        trades = 0
        
        # 测试策略方法
        print(f"\n🔍 测试策略方法...")
        
        for i in range(100, min(500, len(data)), 10):  # 只测试前500条
            current_data = data.iloc[:i+1]
            current_price = data['close'].iloc[i]
            current_time = data.index[i]
            
            try:
                # 测试AI策略
                ai_signal = self.strategy.should_open_position(current_data, current_price)
                
                # 测试过滤器 - 注意参数数量
                filter_signal = self.filters.check_all_filters(current_data, current_price)
                
                if ai_signal:
                    signals += 1
                    print(f"   📡 AI策略信号: 价格 ${current_price:.2f}")
                    
                if filter_signal:
                    print(f"   ✅ 过滤器通过: 价格 ${current_price:.2f}")
                    
                if ai_signal and filter_signal:
                    if self.current_capital > 1000:
                        position_size = min(self.current_capital * 0.1, 2000)
                        self.current_capital -= position_size
                        
                        self.trade_history.append({
                            'time': current_time,
                            'action': 'BUY', 
                            'price': current_price,
                            'size': position_size
                        })
                        trades += 1
                        print(f"🎯 执行交易! 价格: ${current_price:.2f}")
                        
            except Exception as e:
                print(f"⚠️ 策略执行错误: {e}")
                continue
        
        # 计算绩效
        total_return = self.current_capital - self.initial_capital
        total_return_percent = (total_return / self.initial_capital) * 100
        
        print(f"\n📊 修复版测试结果:")
        print(f"   📡 AI策略信号: {signals}次")
        print(f"   ✅ 执行交易: {trades}次")
        print(f"   💰 最终资金: ${self.current_capital:,.2f}")
        print(f"   📈 总收益率: {total_return_percent:.2f}%")
        
        return {
            'signals': signals,
            'trades': trades,
            'final_capital': self.current_capital,
            'return_percent': total_return_percent
        }

if __name__ == "__main__":
    backtest = FixedAIBacktest(initial_capital=10000)
    results = backtest.run_fixed_test(days=30)
    
    print(f"\n🔍 问题诊断:")
    if results['signals'] == 0:
        print("   ❌ 问题: AI策略没有产生任何信号")
        print("   💡 可能原因: should_open_position 方法条件过于严格")
    elif results['trades'] == 0:
        print("   ❌ 问题: 有信号但过滤器未通过")
        print("   💡 可能原因: 开仓过滤器条件过于严格")
    else:
        print("   ✅ 成功! AI策略现在可以正常工作")
        
    print(f"\n🎯 下一步:")
    print("   1. 检查 should_open_position 方法逻辑")
    print("   2. 调整开仓过滤器的阈值参数")
    print("   3. 重新运行完整回测")
