"""
修复backtest.py中的Backtest类
"""

def check_backtest_file():
    """检查backtest.py内容"""
    try:
        with open('backtest.py', 'r') as f:
            content = f.read()
        print("📄 backtest.py内容预览:")
        print("=" * 50)
        print(content[:500] + "..." if len(content) > 500 else content)
        print("=" * 50)
        
        # 检查是否有Backtest类
        if 'class Backtest' in content:
            print("✅ backtest.py 中有Backtest类定义")
            return True
        else:
            print("❌ backtest.py 中没有Backtest类定义")
            return False
    except Exception as e:
        print(f"❌ 读取backtest.py失败: {e}")
        return False

def create_proper_backtest():
    """创建正确的Backtest类"""
    backtest_content = '''
import numpy as np
from config import Config

class Backtest:
    """完整的回测系统"""
    
    def __init__(self, strategy, config):
        self.strategy = strategy
        self.config = config
        self.trades = []
        self.positions = []
        self.performance_metrics = {}
    
    def run(self, prices, initial_balance=10000):
        """运行回测"""
        print(f"�� 开始回测，数据长度: {len(prices)}")
        
        balance = initial_balance
        position = 0
        position_entry_price = 0
        trades = []
        equity_curve = []
        
        for i in range(len(prices)):
            current_price = prices[i]
            
            # 计算当前权益
            current_equity = balance + (position * current_price if position > 0 else 0)
            equity_curve.append(current_equity)
            
            if i < 10:  # 跳过前几个数据点
                continue
                
            # 获取历史数据切片
            historical_data = prices[max(0, i-50):i+1]
            
            try:
                # 获取策略信号
                signal_result = self.strategy.should_open_position(historical_data, current_price)
                
                # 解析信号结果
                if isinstance(signal_result, tuple):
                    should_buy, confidence, message = signal_result
                else:
                    should_buy = signal_result
                    confidence = 0.5
                    message = "默认信号"
                
                # 交易逻辑
                if should_buy and position == 0 and balance > 100:
                    # 开仓
                    trade_amount = min(self.config.settings['trade_amount'], balance * 0.2)  # 20%仓位
                    shares = trade_amount / current_price
                    position = shares
                    position_entry_price = current_price
                    balance -= trade_amount
                    
                    trades.append({
                        'type': 'BUY',
                        'price': current_price,
                        'shares': shares,
                        'amount': trade_amount,
                        'timestamp': i,
                        'confidence': confidence,
                        'message': message
                    })
                    print(f"✅ 开仓: ${current_price:.2f}, 仓位: ${trade_amount:.2f}")
                    
                elif position > 0:
                    # 检查止损止盈
                    stop_loss_price = position_entry_price * (1 - self.config.settings['stop_loss'])
                    take_profit_price = position_entry_price * (1 + self.config.settings['take_profit'])
                    
                    if current_price <= stop_loss_price or current_price >= take_profit_price:
                        # 平仓
                        close_amount = position * current_price
                        balance += close_amount
                        
                        profit_loss = close_amount - (position * position_entry_price)
                        profit_loss_percent = (profit_loss / (position * position_entry_price)) * 100
                        
                        trades.append({
                            'type': 'SELL',
                            'price': current_price,
                            'shares': position,
                            'amount': close_amount,
                            'profit_loss': profit_loss,
                            'profit_loss_percent': profit_loss_percent,
                            'timestamp': i,
                            'reason': '止损止盈'
                        })
                        print(f"🔒 平仓: ${current_price:.2f}, 盈亏: ${profit_loss:.2f} ({profit_loss_percent:.2f}%)")
                        position = 0
                        position_entry_price = 0
                        
            except Exception as e:
                print(f"⚠️  回测步骤 {i} 错误: {e}")
                continue
        
        # 计算绩效指标
        final_balance = balance + (position * prices[-1] if position > 0 else 0)
        total_return = (final_balance - initial_balance) / initial_balance * 100
        
        winning_trades = [t for t in trades if t.get('profit_loss', 0) > 0]
        losing_trades = [t for t in trades if t.get('profit_loss', 0) < 0]
        
        win_rate = len(winning_trades) / len(trades) * 100 if trades else 0
        
        self.performance_metrics = {
            'initial_balance': initial_balance,
            'final_balance': final_balance,
            'total_return': total_return,
            'total_return_percent': total_return,
            'total_trades': len(trades),
            'winning_trades': len(winning_trades),
            'losing_trades': len(losing_trades),
            'win_rate': win_rate,
            'trades': trades,
            'equity_curve': equity_curve
        }
        
        return self.performance_metrics
    
    def generate_report(self):
        """生成回测报告"""
        metrics = self.performance_metrics
        if not metrics:
            return "暂无回测数据"
        
        report = f"""
📊 回测报告
================================
�� 初始资金: ${metrics['initial_balance']:,.2f}
💰 最终资金: ${metrics['final_balance']:,.2f}
📈 总收益率: {metrics['total_return']:.2f}%
🔄 交易次数: {metrics['total_trades']}
🎯 胜率: {metrics['win_rate']:.1f}%
✅ 盈利交易: {metrics['winning_trades']}
❌ 亏损交易: {metrics['losing_trades']}
================================
"""
        return report
'''

    # 备份原文件
    import os
    if os.path.exists('backtest.py.backup3'):
        os.remove('backtest.py.backup3')
    os.rename('backtest.py', 'backtest.py.backup3')
    
    # 写入新内容
    with open('backtest.py', 'w') as f:
        f.write(backtest_content)
    
    print("✅ backtest.py 已修复，添加了完整的Backtest类")
    return True

def test_backtest_fix():
    """测试Backtest修复"""
    try:
        from backtest import Backtest
        from config import Config
        
        config = Config()
        
        # 创建简单策略进行测试
        class TestStrategy:
            def should_open_position(self, data, price):
                return True, 0.8, "测试信号"
        
        strategy = TestStrategy()
        backtest = Backtest(strategy, config)
        
        print("✅ Backtest类导入和初始化成功")
        return True
    except Exception as e:
        print(f"❌ Backtest测试失败: {e}")
        return False

if __name__ == "__main__":
    print("🔧 修复Backtest类...")
    
    if not check_backtest_file():
        print("\n🔄 重新创建backtest.py...")
        create_proper_backtest()
    
    print("\n🧪 测试Backtest修复...")
    test_backtest_fix()
    print("\n🎯 Backtest修复完成！")
