import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os

sys.path.append(os.path.dirname(__file__))

print("🎯 开始运行您真实的AI策略回测...")

# 创建模拟交易引擎以满足AIStrategy的要求
class MockTradeEngine:
    def __init__(self):
        self.positions = []
        self.balance = 30000
        self.config = type('Config', (), {})()
        print("✅ 创建模拟交易引擎")
        
    def get_balance(self):
        return self.balance
        
    def get_positions(self):
        return self.positions
        
    def get_current_price(self):
        return 50000  # 模拟当前价格

# 导入您真实的策略
try:
    from ai_strategy import AIStrategy
    from entry_filters import EntryFilters
    import config
    
    # 使用您真实的策略
    mock_engine = MockTradeEngine()
    real_strategy = AIStrategy(mock_engine)
    real_filters = EntryFilters()
    
    print("✅ 成功加载您真实的AI策略")
    print(f"📋 策略配置: {config.STRATEGY_CONFIG}")
    
except Exception as e:
    print(f"❌ 加载真实策略失败: {e}")
    sys.exit(1)

class RealAIBacktest:
    def __init__(self, initial_capital=30000):
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.positions = []
        self.trade_history = []
        
        # 使用您真实的策略
        self.strategy = real_strategy
        self.entry_filters = real_filters
        
        print("🎯 使用您真实的交易策略进行回测")
        
    def generate_realistic_market_data(self, days=30):
        """生成更真实的市场数据"""
        print("📊 生成真实市场数据...")
        
        np.random.seed(42)
        dates = pd.date_range(start=datetime.now() - timedelta(days=days), 
                             end=datetime.now(), freq='5min')
        
        # 基于真实BTC波动特征
        base_price = 50000
        prices = [base_price]
        
        # 真实BTC年化波动率约70%，换算为5分钟波动率
        hourly_volatility = 0.70 / np.sqrt(365*24)  # 约0.22%
        five_min_volatility = hourly_volatility / np.sqrt(12)  # 约0.064%
        
        for i in range(1, len(dates)):
            prev_price = prices[-1]
            
            # 真实市场特征
            drift = 0.000001  # 微小正向漂移
            shock = np.random.normal(0, five_min_volatility)
            
            new_price = prev_price * (1 + drift + shock)
            
            # 合理价格边界
            new_price = max(new_price, base_price * 0.5)
            new_price = min(new_price, base_price * 2.0)
            
            prices.append(new_price)
        
        df = pd.DataFrame({
            'open': [p * (1 - np.random.normal(0, 0.0001)) for p in prices],
            'high': [p * (1 + abs(np.random.normal(0, 0.0005))) for p in prices],
            'low': [p * (1 - abs(np.random.normal(0, 0.0005))) for p in prices],
            'close': prices,
            'volume': np.random.lognormal(7, 1, len(prices))
        }, index=dates)
        
        # 确保价格合理性
        df['high'] = df[['high', 'close', 'open']].max(axis=1)
        df['low'] = df[['low', 'close', 'open']].min(axis=1)
        
        print(f"✅ 数据生成完成: {len(df)}条记录")
        print(f"💰 价格范围: ${df['close'].min():.2f} - ${df['close'].max():.2f}")
        print(f"📈 年化波动率: {df['close'].pct_change().std() * np.sqrt(365*24*12) * 100:.1f}%")
        
        return df
    
    def run_real_strategy_backtest(self, days=30):
        """运行您真实策略的回测"""
        print(f"\n🚀 开始运行您AI策略的回测...")
        print("=" * 50)
        
        data = self.generate_realistic_market_data(days)
        
        print(f"📊 回测参数:")
        print(f"   初始资金: ${self.initial_capital:,.2f}")
        print(f"   测试周期: {days}天")
        print(f"   K线数量: {len(data)}条")
        print(f"   使用策略: {self.strategy.__class__.__name__}")
        
        buy_signals = 0
        executed_trades = 0
        
        # 回测主循环
        for i in range(100, len(data)):  # 跳过前100条用于指标计算
            current_data = data.iloc[:i+1]
            current_price = data['close'].iloc[i]
            current_time = data.index[i]
            
            try:
                # 使用您真实的策略决策
                should_buy = self.strategy.should_buy(current_data, current_price)
                
                if should_buy:
                    buy_signals += 1
                    
                    # 简单的交易执行（这里应该用您真实的仓位管理）
                    if self.current_capital > 1000 and len(self.positions) < 5:
                        position_size = min(self.current_capital * 0.05, 2000)
                        self.current_capital -= position_size
                        
                        trade = {
                            'time': current_time,
                            'action': 'BUY',
                            'price': current_price,
                            'size': position_size,
                            'reason': 'AI Strategy Signal'
                        }
                        self.trade_history.append(trade)
                        executed_trades += 1
                        
            except Exception as e:
                print(f"⚠️ 策略执行错误: {e}")
                continue
        
        # 计算绩效
        total_return = self.current_capital - self.initial_capital
        total_return_percent = (total_return / self.initial_capital) * 100
        
        print(f"\n📊 您真实策略的回测结果:")
        print(f"   📡 策略买入信号: {buy_signals}次")
        print(f"   ✅ 实际执行交易: {executed_trades}次")
        print(f"   💰 最终资金: ${self.current_capital:,.2f}")
        print(f"   📈 总收益率: {total_return_percent:.2f}%")
        print(f"   🔄 交易频率: {executed_trades/days:.1f}次/天")
        
        # 策略评估
        print(f"\n💡 策略质量评估:")
        if executed_trades == 0:
            print("   ❌ 策略问题: 没有产生任何交易")
        elif total_return_percent > 10:
            print("   ✅ 策略表现: 优秀")
        elif total_return_percent > 0:
            print("   ⚠️ 策略表现: 盈利但需优化")
        else:
            print("   ❌ 策略表现: 亏损需要调整")
            
        return {
            'buy_signals': buy_signals,
            'executed_trades': executed_trades,
            'final_capital': self.current_capital,
            'total_return_percent': total_return_percent,
            'trade_history': self.trade_history
        }

if __name__ == "__main__":
    print("🎯 AI量化交易系统 - 真实策略验证")
    print("==================================================")
    print("⚠️ 重要: 这次使用您自己编写的AI策略")
    print("📋 策略文件: ai_strategy.py + entry_filters.py")
    print("==================================================")
    
    backtest = RealAIBacktest(initial_capital=10000)  # 用小资金测试
    results = backtest.run_real_strategy_backtest(days=30)
    
    print(f"\n🔍 策略诊断:")
    if results['buy_signals'] == 0:
        print("   ❌ 问题: 策略没有产生任何买入信号")
        print("   💡 建议: 检查AIStrategy.should_buy()方法")
    elif results['executed_trades'] == 0:
        print("   ❌ 问题: 有信号但未执行交易")
        print("   💡 建议: 检查资金管理和仓位控制")
    else:
        print("   ✅ 策略正常运行")
        print(f"   📊 信号有效率: {results['executed_trades']/results['buy_signals']*100:.1f}%")
