#!/usr/bin/env python3
"""
实盘交易策略 - 适配真实交易所API
基于稳定策略，添加实盘特定功能
"""

import time
import json
from datetime import datetime
# 注意: 实际使用时需要安装 python-binance
# pip install python-binance

class LiveTradingStrategy:
    def __init__(self, config_file='trading_config.json'):
        # 加载配置
        with open(config_file, 'r') as f:
            self.config = json.load(f)
        
        # 策略参数
        self.strategy_config = self.config['strategy']
        self.risk_config = self.config['risk_management']
        
        # 交易状态
        self.current_balance = self.config['test_balance']
        self.positions = []
        self.trades = []
        self.last_trade_time = None
        
        # 风险控制状态
        self.daily_profit = 0
        self.consecutive_losses = 0
        self.max_drawdown = 0
        self.peak_balance = self.current_balance
        
        print("🚀 实盘交易策略初始化完成")
        print(f"   测试资金: ${self.current_balance}")
        print(f"   交易对: {self.config['symbol']}")
        print(f"   时间框架: {self.config['timeframe']}")
    
    def connect_exchange(self):
        """连接交易所（模拟版本）"""
        print("🔗 连接交易所...")
        
        # 模拟连接过程
        time.sleep(1)
        
        # 实际代码应该这样写:
        # from binance.client import Client
        # self.client = Client(api_key, api_secret, testnet=True)
        
        print("✅ 交易所连接成功（模拟）")
        return True
    
    def get_market_data(self):
        """获取市场数据（模拟版本）"""
        # 模拟市场数据
        import random
        current_price = 50000 + random.randint(-1000, 1000)
        
        # 模拟技术指标
        market_data = {
            'symbol': self.config['symbol'],
            'price': current_price,
            'timestamp': datetime.now(),
            'indicators': {
                'MA_10': current_price * (1 + random.uniform(-0.001, 0.001)),
                'MA_50': current_price * (1 + random.uniform(-0.002, 0.002)),
                'volume': random.randint(1000, 5000)
            }
        }
        
        return market_data
    
    def check_risk_limits(self):
        """检查风险限制"""
        # 检查每日亏损限制
        if self.daily_profit <= -self.risk_config['daily_loss_limit'] * self.peak_balance:
            print(f"🚨 达到每日亏损限制: ${self.daily_profit:.2f}")
            return False
        
        # 检查最大回撤限制
        current_drawdown = (self.peak_balance - self.current_balance) / self.peak_balance
        if current_drawdown >= self.risk_config['max_drawdown_limit']:
            print(f"🚨 达到最大回撤限制: {current_drawdown:.1%}")
            return False
        
        # 检查连续亏损限制
        if self.consecutive_losses >= self.risk_config['consecutive_loss_limit']:
            print(f"🚨 达到连续亏损限制: {self.consecutive_losses}次")
            return False
        
        return True
    
    def calculate_position_size(self, price):
        """计算仓位大小"""
        margin = self.current_balance * self.strategy_config['first_position_ratio']
        position_value = margin * self.strategy_config['leverage']
        position_size = position_value / price
        
        return {
            'size': position_size,
            'margin': margin,
            'stop_loss_amount': self.current_balance * self.strategy_config['max_loss_per_trade']
        }
    
    def should_open_position(self, market_data):
        """开仓条件判断"""
        ma_short = market_data['indicators']['MA_10']
        ma_long = market_data['indicators']['MA_50']
        current_price = market_data['price']
        
        # 趋势强度计算
        trend_strength = abs(ma_short - ma_long) / ma_long
        
        # 简单趋势判断
        if ma_short > ma_long and trend_strength > 0.001:
            return "long"
        elif ma_short < ma_long and trend_strength > 0.001:
            return "short"
        
        return None
    
    def execute_trade(self, position_type, market_data):
        """执行交易"""
        if not self.check_risk_limits():
            print("❌ 交易被风险控制阻止")
            return None
        
        # 计算仓位
        position_calc = self.calculate_position_size(market_data['price'])
        
        # 模拟订单执行
        trade = {
            'id': len(self.trades) + 1,
            'type': position_type,
            'entry_price': market_data['price'],
            'size': position_calc['size'],
            'margin': position_calc['margin'],
            'timestamp': market_data['timestamp'],
            'status': 'open'
        }
        
        self.positions.append(trade)
        self.last_trade_time = market_data['timestamp']
        
        print(f"📈 开仓: {position_type} | 价格: ${market_data['price']:.2f} | 保证金: ${position_calc['margin']:.2f}")
        
        return trade
    
    def check_exit_conditions(self, position, market_data):
        """检查退出条件"""
        current_price = market_data['price']
        
        # 计算当前盈利
        if position['type'] == 'long':
            profit = (current_price - position['entry_price']) * position['size']
        else:  # short
            profit = (position['entry_price'] - current_price) * position['size']
        
        profit_pct = profit / position['margin']
        
        # 金额止损
        if profit <= -position['margin'] * self.strategy_config['max_loss_per_trade']:
            return "loss_limit", profit
        
        # 止盈条件 (简化版本)
        if profit_pct >= 0.03:  # 3%止盈
            return "take_profit", profit
        
        return None, profit
    
    def close_position(self, position, market_data, exit_reason, profit):
        """平仓"""
        position['exit_price'] = market_data['price']
        position['exit_time'] = market_data['timestamp']
        position['profit'] = profit
        position['status'] = 'closed'
        position['exit_reason'] = exit_reason
        
        # 更新资金
        self.current_balance += profit
        self.daily_profit += profit
        
        # 更新风险状态
        if profit > 0:
            self.consecutive_losses = 0
            if self.current_balance > self.peak_balance:
                self.peak_balance = self.current_balance
        else:
            self.consecutive_losses += 1
        
        # 计算回撤
        current_drawdown = (self.peak_balance - self.current_balance) / self.peak_balance
        if current_drawdown > self.max_drawdown:
            self.max_drawdown = current_drawdown
        
        # 移动到交易历史
        self.trades.append(position)
        self.positions.remove(position)
        
        profit_color = "💰" if profit > 0 else "💸"
        print(f"  {profit_color} 平仓[{exit_reason}]: 盈亏${profit:.2f} | 资金: ${self.current_balance:.2f}")
    
    def run_live_test(self, duration_minutes=60):
        """运行实盘测试"""
        print(f"🧪 开始实盘测试 - 时长: {duration_minutes}分钟")
        print("=" * 50)
        
        # 连接交易所
        if not self.connect_exchange():
            print("❌ 交易所连接失败")
            return
        
        start_time = datetime.now()
        test_end_time = start_time + timedelta(minutes=duration_minutes)
        
        while datetime.now() < test_end_time:
            try:
                # 获取市场数据
                market_data = self.get_market_data()
                
                # 检查现有仓位
                for position in self.positions[:]:
                    exit_reason, profit = self.check_exit_conditions(position, market_data)
                    if exit_reason:
                        self.close_position(position, market_data, exit_reason, profit)
                
                # 检查开仓条件
                if len(self.positions) == 0:
                    position_type = self.should_open_position(market_data)
                    if position_type:
                        self.execute_trade(position_type, market_data)
                
                # 显示状态
                self.display_status()
                
                # 等待下一次迭代
                time.sleep(5)  # 5秒间隔
                
            except Exception as e:
                print(f"❌ 交易循环错误: {e}")
                time.sleep(10)  # 错误后等待更久
        
        # 测试结束，平掉所有仓位
        for position in self.positions[:]:
            market_data = self.get_market_data()
            _, profit = self.check_exit_conditions(position, market_data)
            self.close_position(position, market_data, "test_end", profit)
        
        self.generate_test_report()
    
    def display_status(self):
        """显示交易状态"""
        win_count = len([t for t in self.trades if t['profit'] > 0])
        total_trades = len(self.trades)
        win_rate = win_count / total_trades if total_trades > 0 else 0
        
        print(f"\r📊 状态: 交易{total_trades}次 | 胜率{win_rate:.1%} | 资金${self.current_balance:.2f} | 持仓{len(self.positions)}", end="")
    
    def generate_test_report(self):
        """生成测试报告"""
        total_profit = sum(t['profit'] for t in self.trades)
        win_trades = [t for t in self.trades if t['profit'] > 0]
        loss_trades = [t for t in self.trades if t['profit'] <= 0]
        
        report = {
            'test_date': datetime.now().isoformat(),
            'initial_balance': self.config['test_balance'],
            'final_balance': self.current_balance,
            'total_profit': total_profit,
            'total_trades': len(self.trades),
            'win_rate': len(win_trades) / len(self.trades) if self.trades else 0,
            'profit_factor': sum(t['profit'] for t in win_trades) / abs(sum(t['profit'] for t in loss_trades)) if loss_trades else float('inf'),
            'max_drawdown': self.max_drawdown,
            'consecutive_losses': self.consecutive_losses,
            'daily_profit': self.daily_profit
        }
        
        with open('live_test_report.json', 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n\n📊 实盘测试报告:")
        print(f"  初始资金: ${report['initial_balance']:.2f}")
        print(f"  最终资金: ${report['final_balance']:.2f}")
        print(f"  总盈亏: ${report['total_profit']:.2f}")
        print(f"  交易次数: {report['total_trades']}")
        print(f"  胜率: {report['win_rate']:.1%}")
        print(f"  最大回撤: {report['max_drawdown']:.1%}")
        
        return report

# 模拟timedelta
from datetime import timedelta

def main():
    """主测试函数"""
    print("🎯 实盘交易策略测试")
    print("=" * 50)
    
    strategy = LiveTradingStrategy()
    
    # 运行简短测试
    strategy.run_live_test(duration_minutes=2)  # 2分钟测试
    
    print(f"\n💡 测试完成!")
    print("下一步可以:")
    print("1. 配置真实的交易所API密钥")
    print("2. 增加测试时长")
    print("3. 分析测试结果并优化参数")

if __name__ == "__main__":
    main()
