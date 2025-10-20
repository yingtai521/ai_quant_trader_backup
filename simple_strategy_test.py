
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
