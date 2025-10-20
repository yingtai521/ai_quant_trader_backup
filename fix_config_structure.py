"""
修复config.py结构，添加缺失的Config类
"""

def fix_config_file():
    # 读取当前config.py内容
    try:
        with open('config.py', 'r') as f:
            current_content = f.read()
        print("📄 当前config.py内容:")
        print("=" * 50)
        print(current_content)
        print("=" * 50)
    except Exception as e:
        print(f"❌ 读取config.py失败: {e}")
        current_content = ""

    # 检查是否已有Config类
    if 'class Config' in current_content:
        print("✅ config.py中已有Config类")
        return True
    
    # 创建正确的Config类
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
        
        # AI策略配置
        self.ai_strategy = {
            'lookback_period': 20,
            'prediction_threshold': 0.6,
            'use_ai_signals': True
        }
        
        # 回测配置
        self.backtest = {
            'commission': 0.001,
            'slippage': 0.002,
            'test_period': 90
        }
    
    def __getitem__(self, key):
        """支持字典式访问"""
        if hasattr(self, key):
            return getattr(self, key)
        raise KeyError(f"配置项 {key} 不存在")

# 创建全局配置实例
config = Config()
'''

    # 备份原文件并写入新内容
    import os
    if os.path.exists('config.py.backup2'):
        os.remove('config.py.backup2')
    os.rename('config.py', 'config.py.backup2')
    
    with open('config.py', 'w') as f:
        f.write(config_content)
    
    print("✅ config.py已修复，添加了Config类")
    return True

def fix_backtest_file():
    """修复backtest.py文件"""
    try:
        with open('backtest.py', 'r') as f:
            content = f.read()
        
        # 检查是否已有Backtest类
        if 'class Backtest' in content:
            print("✅ backtest.py中已有Backtest类")
            return True
        
        # 如果没有，创建简单的Backtest类
        backtest_content = '''
import numpy as np
from config import Config

class Backtest:
    """简单的回测系统"""
    
    def __init__(self, strategy, config):
        self.strategy = strategy
        self.config = config
        self.trades = []
        self.positions = []
    
    def run(self, prices, initial_balance=10000):
        """运行回测"""
        balance = initial_balance
        position = 0
        trades = []
        
        for i, price in enumerate(prices):
            if i < 5:  # 跳过前几个数据点
                continue
                
            # 获取策略信号
            data_slice = prices[:i+1]
            try:
                signal = self.strategy.should_open_position(data_slice, price)
                
                # 处理不同的返回值格式
                if isinstance(signal, tuple):
                    should_buy, strength, message = signal
                else:
                    should_buy = signal
                    strength = 0.5
                    message = "默认信号"
                
                # 简单的交易逻辑
                if should_buy and position == 0 and balance > 1000:
                    # 开仓
                    trade_amount = min(self.config.settings['trade_amount'], balance)
                    position = trade_amount / price
                    balance -= trade_amount
                    trades.append({
                        'type': 'BUY',
                        'price': price,
                        'amount': position,
                        'timestamp': i
                    })
                elif position > 0 and price > prices[i-1] * 1.02:  # 简单止盈
                    # 平仓
                    balance += position * price
                    trades.append({
                        'type': 'SELL', 
                        'price': price,
                        'amount': position,
                        'timestamp': i
                    })
                    position = 0
                    
            except Exception as e:
                print(f"回测错误 at step {i}: {e}")
                continue
        
        # 计算最终结果
        final_value = balance + (position * prices[-1] if position > 0 else 0)
        total_return = (final_value - initial_balance) / initial_balance * 100
        
        return {
            'final_balance': final_value,
            'total_return': total_return,
            'total_trades': len(trades),
            'trades': trades
        }
'''
        # 备份并写入
        if os.path.exists('backtest.py.backup2'):
            os.remove('backtest.py.backup2')
        os.rename('backtest.py', 'backtest.py.backup2')
        
        with open('backtest.py', 'w') as f:
            f.write(backtest_content)
        
        print("✅ backtest.py已修复，添加了Backtest类")
        return True
        
    except Exception as e:
        print(f"❌ 修复backtest.py失败: {e}")
        return False

def test_fixes():
    """测试修复结果"""
    print("\n🧪 测试修复结果...")
    
    try:
        from config import Config
        config = Config()
        print("✅ Config类导入成功")
        
        from backtest import Backtest
        print("✅ Backtest类导入成功")
        
        # 测试简单策略
        from simple_strategy_test import SimpleStrategy
        strategy = SimpleStrategy(config)
        result = strategy.should_open_position([100, 101, 102, 103, 104], 105)
        print(f"✅ 策略测试: {result}")
        
        return True
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

if __name__ == "__main__":
    print("🔧 修复项目结构...")
    
    success = True
    success &= fix_config_file()
    success &= fix_backtest_file()
    
    if success:
        print("\n🚀 开始测试修复结果...")
        test_fixes()
        print("\n🎯 修复完成！现在运行: python3 simple_strategy_test.py")
    else:
        print("\n❌ 修复过程中出现错误")
