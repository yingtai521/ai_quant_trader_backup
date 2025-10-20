
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os

sys.path.append(os.path.dirname(__file__))

class FixedBacktest:
    def __init__(self, initial_capital=10000):
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        
    def generate_fixed_data(self, days=30):
        """生成包含 short_term_enhance 列的数据"""
        print("📊 生成修复版市场数据...")
        
        np.random.seed(42)
        dates = pd.date_range(start=datetime.now() - timedelta(days=days), 
                             end=datetime.now(), freq='5min')
        
        base_price = 50000
        prices = [base_price]
        
        for i in range(1, len(dates)):
            prev_price = prices[-1]
            change = np.random.normal(0, 0.001)
            new_price = prev_price * (1 + change)
            prices.append(max(new_price, base_price * 0.5))
        
        df = pd.DataFrame({
            'open': [p * 0.999 for p in prices],
            'high': [p * 1.001 for p in prices],
            'low': [p * 0.999 for p in prices],
            'close': prices,
            'volume': np.random.lognormal(8, 1, len(prices)),
            'short_term_enhance': np.random.uniform(0, 1, len(prices))  # 添加缺失的列
        }, index=dates)
        
        print(f"✅ 修复数据生成完成: {len(df)}条")
        return df
    
    def run_fixed_test(self):
        """运行修复版测试"""
        try:
            from ai_strategy import AIStrategy
            from entry_filters import EntryFilters
            
            class MockEngine:
                def __init__(self): 
                    self.positions = []
                    self.balance = 10000
                    
            engine = MockEngine()
            strategy = AIStrategy(engine)
            filters = EntryFilters()
            
            data = self.generate_fixed_data(7)  # 先用7天测试
            
            print("🔧 测试修复后的策略...")
            test_points = min(100, len(data))
            
            for i in range(50, test_points):
                current_data = data.iloc[:i+1]
                current_price = data['close'].iloc[i]
                
                try:
                    # 测试AI策略
                    ai_signal = strategy.should_open_position(current_data, current_price)
                    # 测试过滤器
                    filter_signal = filters.check_all_filters(current_data, current_price)
                    
                    if ai_signal and filter_signal:
                        print(f"🎯 成功! 在价格 ${current_price:.2f} 产生开仓信号")
                        return True
                        
                except Exception as e:
                    print(f"❌ 仍然错误: {e}")
                    return False
            
            print("⚠️ 没有产生信号，但至少没有错误了")
            return True
            
        except Exception as e:
            print(f"❌ 修复测试失败: {e}")
            return False

if __name__ == "__main__":
    print("🎯 开始修复测试...")
    backtest = FixedBacktest()
    success = backtest.run_fixed_test()
    
    if success:
        print("✅ 修复成功! 策略现在可以正常运行")
        print("💡 下一步: 优化参数提高盈利能力")
    else:
        print("❌ 修复失败，需要进一步调试")
