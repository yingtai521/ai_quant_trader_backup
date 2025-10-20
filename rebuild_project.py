"""
重建AI量化交易项目核心文件
"""

import os

def create_config_py():
    """创建完整的配置文件"""
    config_content = '''
class Config:
    def __init__(self):
        # 交易配置
        self.settings = {
            'initial_balance': 10000,
            'trade_amount': 1000,
            'max_position_size': 5000,
            'stop_loss': 0.05,
            'take_profit': 0.10
        }
        
        # 策略配置
        self.entry_filters = {
            'min_signal_strength': 0.3,
            'max_daily_trades': 10,
            'cooling_period': 30
        }
        
        # AI配置
        self.ai_strategy = {
            'lookback_period': 20,
            'prediction_threshold': 0.6
        }
        
        # 回测配置
        self.backtest = {
            'commission': 0.001,
            'slippage': 0.002
        }
    
    def __getitem__(self, key):
        return getattr(self, key)

config = Config()
'''
    
    with open('config.py', 'w') as f:
        f.write(config_content)
    print("✅ config.py 已创建")

def create_simple_strategy():
    """创建简单策略测试文件"""
    strategy_content = '''
import random
from config import Config

class SimpleStrategy:
    def __init__(self, config):
        self.config = config
    
    def should_open_position(self, data, current_price):
        """简单随机策略用于测试"""
        if len(data) < 5:
            return False
        
        # 简单价格动量策略
        recent_trend = current_price - data[-5]
        
        if recent_trend > 0 and random.random() > 0.7:
            return True, 0.8, "上涨趋势"
        else:
            return False, 0.2, "观望"

def test_strategy():
    config = Config()
    strategy = SimpleStrategy(config)
    
    # 测试数据
    test_data = [100, 101, 102, 103, 104, 105]
    result = strategy.should_open_position(test_data, 105)
    print(f"策略信号: {result}")
    
    return result

if __name__ == "__main__":
    test_strategy()
'''
    
    with open('simple_strategy_test.py', 'w') as f:
        f.write(strategy_content)
    print("✅ simple_strategy_test.py 已创建")

if __name__ == "__main__":
    print("🔧 重建项目核心文件...")
    create_config_py()
    create_simple_strategy()
    print("🚀 重建完成！运行: python3 simple_strategy_test.py")
