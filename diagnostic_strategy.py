"""
诊断版本 - 移除杠杆，验证基础逻辑
"""
import numpy as np

def diagnostic_strategy(prices):
    """简化诊断策略，不使用杠杆"""
    initial_balance = 10000
    balance = initial_balance
    position = 0
    entry_price = 0
    trades = []
    
    print("🔍 开始诊断测试...")
    
    for i in range(50, len(prices)):
        current_price = prices[i]
        
        # 简化入场逻辑
        if position == 0 and i > 50:
            short_ma = np.mean(prices[i-10:i])
            long_ma = np.mean(prices[i-30:i])
            
            if short_ma > long_ma * 1.01:
                # 不使用杠杆，直接使用资金比例
                position_value = initial_balance * 0.005  # 0.5%
                position = position_value / current_price
                entry_price = current_price
                trades.append({'action': 'BUY', 'price': current_price, 'size': position})
                print(f"入场: {current_price:.2f}, 仓位: {position:.4f}")
        
        # 简化出场逻辑
        if position > 0:
            current_profit = (current_price - entry_price) / entry_price
            
            # 固定止损
            if current_profit <= -0.01:  # 1%
                profit = (current_price - entry_price) * position
                trades.append({'action': 'SELL', 'price': current_price, 'profit': profit})
                print(f"止损: {current_price:.2f}, 盈利: {profit:.2f}")
                position = 0
            
            # 固定止盈
            elif current_profit >= 0.05:  # 5%
                profit = (current_price - entry_price) * position
                trades.append({'action': 'SELL', 'price': current_price, 'profit': profit})
                print(f"止盈: {current_price:.2f}, 盈利: {profit:.2f}")
                position = 0
    
    # 计算最终结果
    if position > 0:
        final_value = position * prices[-1]
        profit = final_value - (position * entry_price)
        trades.append({'action': 'SELL', 'price': prices[-1], 'profit': profit})
    
    total_profit = sum([t.get('profit', 0) for t in trades if t['action'] == 'SELL'])
    total_return = total_profit / initial_balance * 100
    
    print(f"诊断结果: 收益率 {total_return:.2f}%")
    return total_return, trades
