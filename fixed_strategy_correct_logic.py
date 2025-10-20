import numpy as np

def run_strategy_correct_logic(prices, strategy_name="BTC"):
    """使用正确逻辑的策略版本 - 每次加仓基于初始开仓价"""
    print(f"\n🎯 在 {strategy_name} 上测试正确逻辑策略...")
    
    # 您的策略核心参数
    initial_balance = 10000
    first_position_ratio = 0.005  # 0.5%
    leverage = 100
    initial_stop_loss = 0.01  # 1%
    
    # 模拟策略执行
    balance = initial_balance
    position = 0
    entry_price = 0  # 初始开仓价格
    trades = []
    pyramid_count = 0
    max_pyramid = 10
    
    # 记录每个仓位段
    position_segments = []
    
    for i in range(50, len(prices)):
        current_price = prices[i]
        
        # 简化的趋势入场逻辑
        if position == 0 and i > 50:
            short_ma = np.mean(prices[i-10:i])
            long_ma = np.mean(prices[i-30:i])
            trend_strength = (short_ma - long_ma) / long_ma
            trend_direction = 1 if trend_strength > 0 else -1
            
            if trend_direction == 1:
                position_size = initial_balance * first_position_ratio * leverage / current_price
                position = position_size
                entry_price = current_price  # 记录初始开仓价格
                position_segments = [[position_size, current_price]]
                
                trades.append({
                    'action': 'BUY', 
                    'price': current_price,
                    'size': position_size,
                    'reason': f'上涨趋势入场'
                })
    
        # 持仓管理
        if position > 0:
            # ✅ 修复：计算相对于初始开仓价的涨幅
            price_increase_from_entry = (current_price - entry_price) / entry_price
            
            # ✅ 修复：使用加权平均价格计算当前盈亏（仅用于资金管理）
            total_invested = sum(seg[0] * seg[1] for seg in position_segments)
            weighted_entry_price = total_invested / position
            current_profit_ratio_weighted = (current_price - weighted_entry_price) / weighted_entry_price
            
            current_loss_ratio = (weighted_entry_price - current_price) / weighted_entry_price
            
            # ✅ 修复：加仓条件基于初始开仓价，每次固定0.2%
            target_increase = (pyramid_count + 1) * 0.002  # 0.2%, 0.4%, ..., 2.0%
            
            if (pyramid_count < max_pyramid and 
                price_increase_from_entry >= target_increase):
                
                # 使用加权盈亏计算加仓资金（资金管理）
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
                    'reason': f'第{pyramid_count}次加仓，从初始价上涨{price_increase_from_entry:.2%}'
                })
            
            # 止损检查（基于加权平均成本）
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
            
            # 移动止盈检查（基于加权平均成本）
            recent_prices = prices[max(0, i-20):i+1]
            highest_price = max([weighted_entry_price] + recent_prices)
            
            if current_profit_ratio_weighted >= 0.03:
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
            
            elif current_profit_ratio_weighted >= 0.07:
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
    print(f"   最大加仓次数: {pyramid_count}")
    
    if sell_trades:
        profits = [t['profit'] for t in sell_trades]
        winning_trades = [p for p in profits if p > 0]
        win_rate = len(winning_trades) / len(profits) * 100 if profits else 0
        
        print(f"   胜率: {win_rate:.1f}%")
        
        if winning_trades:
            avg_win = np.mean(winning_trades)
            losing_trades = [p for p in profits if p < 0]
            avg_loss = np.mean(losing_trades) if losing_trades else 0
            
            print(f"   平均盈利: ${avg_win:.2f}")
            print(f"   平均亏损: ${avg_loss:.2f}")
            
            if len(profits) > 0:
                best_trade = max(profits)
                worst_trade = min(profits)
                print(f"   最佳交易: ${best_trade:.2f}")
                print(f"   最差交易: ${worst_trade:.2f}")
    
    return total_return, trades

# 测试正确逻辑
def test_correct_logic():
    """测试正确逻辑的策略"""
    print("�� 测试正确逻辑策略")
    print("=" * 50)
    
    # 创建测试数据 - 价格从50000涨到51000（2%涨幅）
    base_price = 50000
    target_price = 51000  # 2%涨幅
    
    # 创建线性上涨的数据
    days = 100
    prices = np.linspace(base_price, target_price, days)
    
    returns, trades = run_strategy_correct_logic(prices, "CorrectLogic")
    
    print(f"\n✅ 正确逻辑验证:")
    print(f"   初始价格: ${base_price:,}")
    print(f"   最终价格: ${target_price:,}")
    print(f"   价格涨幅: {(target_price - base_price) / base_price * 100:.2f}%")
    print(f"   完成加仓次数: {max([t.get('count', 0) for t in trades if t['action'] == 'PYRAMID'])}")
    print(f"   预期: 10次加仓（2%涨幅完成所有加仓）")

test_correct_logic()
