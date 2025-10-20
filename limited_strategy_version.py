import numpy as np

def run_strategy_with_limits(prices, strategy_name="BTC", max_total_position_value=50000):
    """带有限制的策略版本"""
    print(f"\n🎯 在 {strategy_name} 上测试限制版本策略...")
    
    # 您的策略核心参数
    initial_balance = 10000
    first_position_ratio = 0.005  # 0.5%
    leverage = 100
    initial_stop_loss = 0.01  # 1%
    
    # 模拟策略执行
    balance = initial_balance
    position = 0
    entry_price = 0
    trades = []
    pyramid_count = 0
    max_pyramid = 10
    
    # 记录每个仓位段
    position_segments = []
    
    for i in range(50, len(prices)):
        current_price = prices[i]
        
        # 计算当前总仓位价值
        current_position_value = position * current_price
        
        # 🆕 限制: 如果总仓位价值超过限制，不允许加仓
        if current_position_value > max_total_position_value:
            # 可以平仓，但不能加仓
            pass
        
        # 简化的趋势入场逻辑
        if position == 0 and i > 50:
            short_ma = np.mean(prices[i-10:i])
            long_ma = np.mean(prices[i-30:i])
            trend_strength = (short_ma - long_ma) / long_ma
            trend_direction = 1 if trend_strength > 0 else -1
            
            if trend_direction == 1:
                position_size = initial_balance * first_position_ratio * leverage / current_price
                position = position_size
                entry_price = current_price
                position_segments = [[position_size, current_price]]
                
                trades.append({
                    'action': 'BUY', 
                    'price': current_price,
                    'size': position_size,
                    'reason': f'上涨趋势入场'
                })
    
        # 持仓管理
        if position > 0:
            # 计算加权平均入场价格
            total_invested = sum(seg[0] * seg[1] for seg in position_segments)
            weighted_entry_price = total_invested / position
            
            current_profit_ratio = (current_price - weighted_entry_price) / weighted_entry_price
            current_loss_ratio = (weighted_entry_price - current_price) / weighted_entry_price
            
            # 🆕 限制: 只有在总仓位价值不超过限制时才允许加仓
            if (pyramid_count < max_pyramid and 
                current_profit_ratio > (pyramid_count + 1) * 0.002 and
                current_position_value <= max_total_position_value):
                
                current_value = position * current_price
                current_profit_value = current_value - total_invested
                add_margin = current_profit_value * 0.8
                add_size = (add_margin * leverage) / current_price
                
                position += add_size
                pyramid_count += 1
                position_segments.append([add_size, current_price])
                
                trades.append({
                    'action': 'PYRAMID',
                    'price': current_price, 
                    'size': add_size,
                    'count': pyramid_count,
                    'reason': f'第{pyramid_count}次加仓'
                })
            
            # 止损检查
            if current_loss_ratio >= initial_stop_loss:
                loss_amount = (current_price - weighted_entry_price) * position
                trades.append({
                    'action': 'SELL',
                    'price': current_price,
                    'profit': loss_amount,
                    'reason': f'止损'
                })
                position = 0
                pyramid_count = 0
                position_segments = []
                continue
            
            # 移动止盈检查
            recent_prices = prices[max(0, i-20):i+1]
            highest_price = max([weighted_entry_price] + recent_prices)
            
            if current_profit_ratio >= 0.03:
                retrace = (highest_price - current_price) / highest_price
                if retrace >= 0.20:
                    profit_amount = (current_price - weighted_entry_price) * position
                    trades.append({
                        'action': 'SELL', 
                        'price': current_price,
                        'profit': profit_amount,
                        'reason': f'级别1止盈'
                    })
                    position = 0
                    pyramid_count = 0
                    position_segments = []
            
            elif current_profit_ratio >= 0.07:
                retrace = (highest_price - current_price) / highest_price
                if retrace >= 0.20:
                    profit_amount = (current_price - weighted_entry_price) * position
                    trades.append({
                        'action': 'SELL',
                        'price': current_price,
                        'profit': profit_amount, 
                        'reason': f'级别2止盈'
                    })
                    position = 0
                    pyramid_count = 0
                    position_segments = []
    
    # 最终平仓
    if position > 0:
        total_invested = sum(seg[0] * seg[1] for seg in position_segments)
        weighted_entry_price = total_invested / position
        profit_amount = (prices[-1] - weighted_entry_price) * position
        trades.append({
            'action': 'SELL',
            'price': prices[-1],
            'profit': profit_amount,
            'reason': '持仓结束'
        })
    
    # 统计结果
    sell_trades = [t for t in trades if t['action'] == 'SELL']
    total_profit = sum([t.get('profit', 0) for t in sell_trades])
    total_return = total_profit / initial_balance * 100
    
    print(f"📊 {strategy_name} 策略表现:")
    print(f"   初始资金: ${initial_balance:,.2f}")
    print(f"   最终收益: ${total_profit:,.2f}")
    print(f"   总收益率: {total_return:.2f}%")
    print(f"   交易次数: {len(sell_trades)}")
    print(f"   最大加仓次数: {max([t.get('count', 0) for t in trades if t['action'] == 'PYRAMID'])}")
    
    # 计算最大仓位价值
    max_position_value = 0
    for trade in trades:
        if trade['action'] == 'BUY' or trade['action'] == 'PYRAMID':
            # 这里简化计算，实际需要跟踪每个时间点的仓位
            pass
    
    print(f"   仓位限制: ${max_total_position_value:,}")
    
    return total_return, trades

# 测试限制版本
def test_limited_version():
    """测试限制版本策略"""
    print("🧪 测试限制版本策略")
    print("=" * 50)
    
    # 创建简单的测试数据
    np.random.seed(42)
    days = 100
    base_price = 50000
    
    # 创建稳定数据
    prices = [base_price]
    for i in range(1, days):
        change = np.random.normal(0.0005, 0.01)
        new_price = prices[-1] * (1 + change)
        prices.append(new_price)
    
    # 测试不同限制
    limits = [10000, 20000, 50000]
    
    for limit in limits:
        returns, trades = run_strategy_with_limits(prices, f"Limit${limit:,}", limit)
        print(f"   限制 ${limit:,} -> 收益率: {returns:.2f}%")
        print()

test_limited_version()
