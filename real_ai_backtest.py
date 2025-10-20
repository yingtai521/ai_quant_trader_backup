
"""
真实AI策略回测 - 使用您的真实参数
"""

from config import Config
from ai_strategy_fixed import AIStrategy
import numpy as np

class RealStrategyBacktest:
    """真实策略回测 - 使用您的参数"""
    
    def __init__(self):
        self.config = Config()
        self.strategy = AIStrategy(self.config)
        
        # 您的真实交易参数
        self.initial_position = 0.005  # 0.5%首仓
        self.stop_loss = 0.01          # 1%止损
        self.max_positions = 10        # 10次加仓限制
        
    def run_with_real_parameters(self, prices, initial_balance=10000):
        """使用您的真实参数运行回测"""
        print("🎯 运行真实策略回测")
        print("=" * 40)
        print(f"📋 使用您的参数:")
        print(f"   首仓: {self.initial_position*100}%")
        print(f"   止损: {self.stop_loss*100}%") 
        print(f"   最大加仓: {self.max_positions}次")
        print("=" * 40)
        
        balance = initial_balance
        positions = []  # (entry_price, shares)
        trades = []
        equity_curve = []
        
        for i, price in enumerate(prices):
            if i < 20:  # 等待足够数据
                equity_curve.append(balance)
                continue
            
            # 获取AI策略信号
            historical_data = prices[:i+1]
            should_buy, confidence, message = self.strategy.should_open_position(historical_data, price)
            
            # 风险管理 - 使用您的参数
            if should_buy and len(positions) < self.max_positions:
                # 计算仓位大小 - 使用您的0.5%首仓逻辑
                position_size = balance * self.initial_position
                if balance >= position_size:
                    shares = position_size / price
                    positions.append((price, shares))
                    balance -= position_size
                    trades.append(('BUY', price, position_size, f'置信度: {confidence:.2f}'))
                    print(f"✅ AI开仓: ${price:.2f}, 仓位: ${position_size:.2f}")
            
            # 检查止损
            new_positions = []
            for entry_price, shares in positions:
                profit_ratio = (price - entry_price) / entry_price
                
                # 您的1%止损逻辑
                if profit_ratio <= -self.stop_loss:
                    balance += shares * price
                    trades.append(('SELL', price, shares * (price - entry_price), '止损'))
                    print(f"🔒 AI止损: ${price:.2f}, 亏损: {profit_ratio*100:.2f}%")
                else:
                    new_positions.append((entry_price, shares))
            
            positions = new_positions
            
            # 计算当前权益
            current_equity = balance + sum(shares * price for _, shares in positions)
            equity_curve.append(current_equity)
        
        # 计算最终绩效
        final_equity = equity_curve[-1] if equity_curve else balance
        total_return = (final_equity - initial_balance) / initial_balance * 100
        
        print("=" * 40)
        print(f"📊 真实AI策略回测结果:")
        print(f"💰 初始资金: ${initial_balance:,.2f}")
        print(f"💰 最终资金: ${final_equity:,.2f}")
        print(f"📈 总收益率: {total_return:.2f}%")
        print(f"🔄 交易次数: {len(trades)}")
        print("=" * 40)
        
        return {
            'final_balance': final_equity,
            'total_return': total_return,
            'trades': trades,
            'equity_curve': equity_curve
        }

def main():
    """主函数"""
    backtest = RealStrategyBacktest()
    
    # 生成测试数据（模拟7天市场数据）
    np.random.seed(42)
    base_price = 50000
    prices = [base_price]
    
    for i in range(1008):  # 7天 * 1440分钟 / 10 (简化)
        change = np.random.normal(0, 0.002)  # 随机波动
        new_price = prices[-1] * (1 + change)
        prices.append(max(new_price, 1000))  # 防止价格归零
    
    print(f"📊 模拟7天市场数据: {len(prices)}个价格点")
    results = backtest.run_with_real_parameters(prices)
    
    print("🎯 回测完成 - 这是您真实AI策略的初步测试")
    print("💡 注意: 这还只是模拟数据，需要真实市场数据验证")

if __name__ == "__main__":
    main()
