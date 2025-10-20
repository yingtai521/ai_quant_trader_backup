"""
诊断版本 - 支持多空双向交易
严格按您的策略：根据趋势方向开多单或空单
"""
import json
import os
import numpy as np

def load_real_market_data():
    """加载真实市场数据"""
    market_data = {}
    real_market_dir = "real_market_data"
    
    for file in os.listdir(real_market_dir):
        if file.endswith('.json'):
            file_path = os.path.join(real_market_dir, file)
            try:
                with open(file_path, 'r') as f:
                    data_dict = json.load(f)
                
                if isinstance(data_dict, dict) and 'data' in data_dict:
                    data_list = data_dict['data']
                    prices = []
                    
                    for item in data_list:
                        if isinstance(item, dict) and 'close' in item:
                            prices.append(float(item['close']))
                    
                    if len(prices) > 50:
                        market_data[file] = prices
            except:
                continue
    
    return market_data

def diagnostic_strategy_multidirectional(prices, strategy_name="多空诊断测试"):
    """支持多空双向的诊断策略"""
    initial_balance = 10000
    balance = initial_balance
    position = 0  # 正数表示多单，负数表示空单
    entry_price = 0
    position_type = None  # 'long' 或 'short'
    trades = []
    
    print(f"\n🔍 在 {strategy_name} 上开始多空诊断测试...")
    print(f"数据长度: {len(prices)}, 价格范围: {min(prices):.2f} - {max(prices):.2f}")
    
    for i in range(50, len(prices)):
        current_price = prices[i]
        
        # 趋势判断 - 决定多空方向
        if position == 0 and i > 50:
            short_ma = np.mean(prices[i-10:i])
            long_ma = np.mean(prices[i-30:i])
            trend_strength = (short_ma - long_ma) / long_ma
            
            # 根据趋势强度决定多空
            if abs(trend_strength) > 0.01:  # 1%以上的趋势
                if trend_strength > 0:
                    # 上涨趋势 - 开多单
                    position_value = initial_balance * 0.005  # 0.5%
                    position = position_value / current_price
                    entry_price = current_price
                    position_type = 'long'
                    cost = position * entry_price
                    trades.append({
                        'action': 'BUY_LONG', 
                        'price': current_price, 
                        'size': position, 
                        'cost': cost,
                        'reason': f'上涨趋势，强度{trend_strength:.2%}'
                    })
                    print(f"📈 开多单: {current_price:.2f}, 仓位: {position:.6f}, 成本: ${cost:.2f}")
                
                else:
                    # 下跌趋势 - 开空单
                    position_value = initial_balance * 0.005  # 0.5%
                    position = -position_value / current_price  # 负数表示空单
                    entry_price = current_price
                    position_type = 'short'
                    cost = abs(position) * entry_price
                    trades.append({
                        'action': 'SELL_SHORT', 
                        'price': current_price, 
                        'size': abs(position), 
                        'cost': cost,
                        'reason': f'下跌趋势，强度{trend_strength:.2%}'
                    })
                    print(f"📉 开空单: {current_price:.2f}, 仓位: {abs(position):.6f}, 成本: ${cost:.2f}")
        
        # 持仓管理 - 多空分别处理
        if position != 0:
            if position_type == 'long':
                # 多单管理
                current_value = position * current_price
                entry_value = position * entry_price
                current_profit = current_value - entry_value
                current_profit_ratio = current_profit / entry_value
                
                # 多单止损 - 1%
                if current_profit_ratio <= -0.01:
                    trades.append({
                        'action': 'SELL_LONG', 
                        'price': current_price, 
                        'profit': current_profit,
                        'reason': f'多单止损，亏损{current_profit_ratio:.2%}'
                    })
                    print(f"🛑 多单止损: {current_price:.2f}, 亏损: ${current_profit:.2f} ({current_profit_ratio:.2%})")
                    position = 0
                    position_type = None
                
                # 多单止盈 - 5%
                elif current_profit_ratio >= 0.05:
                    trades.append({
                        'action': 'SELL_LONG', 
                        'price': current_price, 
                        'profit': current_profit,
                        'reason': f'多单止盈，盈利{current_profit_ratio:.2%}'
                    })
                    print(f"🎯 多单止盈: {current_price:.2f}, 盈利: ${current_profit:.2f} ({current_profit_ratio:.2%})")
                    position = 0
                    position_type = None
            
            elif position_type == 'short':
                # 空单管理
                current_value = abs(position) * entry_price  # 空单的entry_value是开仓时的价值
                current_exit_value = abs(position) * current_price  # 平仓需要的价值
                current_profit = current_value - current_exit_value  # 空单盈利计算
                current_profit_ratio = current_profit / current_value
                
                # 空单止损 - 1% (价格上涨导致亏损)
                if current_profit_ratio <= -0.01:
                    trades.append({
                        'action': 'BUY_COVER', 
                        'price': current_price, 
                        'profit': current_profit,
                        'reason': f'空单止损，亏损{current_profit_ratio:.2%}'
                    })
                    print(f"🛑 空单止损: {current_price:.2f}, 亏损: ${current_profit:.2f} ({current_profit_ratio:.2%})")
                    position = 0
                    position_type = None
                
                # 空单止盈 - 5% (价格下跌带来盈利)
                elif current_profit_ratio >= 0.05:
                    trades.append({
                        'action': 'BUY_COVER', 
                        'price': current_price, 
                        'profit': current_profit,
                        'reason': f'空单止盈，盈利{current_profit_ratio:.2%}'
                    })
                    print(f"🎯 空单止盈: {current_price:.2f}, 盈利: ${current_profit:.2f} ({current_profit_ratio:.2%})")
                    position = 0
                    position_type = None
    
    # 计算最终结果
    if position != 0:
        if position_type == 'long':
            final_value = position * prices[-1]
            entry_value = position * entry_price
            profit = final_value - entry_value
            trades.append({
                'action': 'SELL_LONG', 
                'price': prices[-1], 
                'profit': profit,
                'reason': '多单持仓结束'
            })
            print(f"⏹️ 多单平仓: {prices[-1]:.2f}, 盈利: ${profit:.2f}")
        else:
            current_value = abs(position) * entry_price
            current_exit_value = abs(position) * prices[-1]
            profit = current_value - current_exit_value
            trades.append({
                'action': 'BUY_COVER', 
                'price': prices[-1], 
                'profit': profit,
                'reason': '空单持仓结束'
            })
            print(f"⏹️ 空单平仓: {prices[-1]:.2f}, 盈利: ${profit:.2f}")
    
    # 统计结果
    close_trades = [t for t in trades if t['action'] in ['SELL_LONG', 'BUY_COVER']]
    total_profit = sum([t.get('profit', 0) for t in close_trades])
    total_return = total_profit / initial_balance * 100
    
    print(f"📊 {strategy_name} 多空诊断结果:")
    print(f"   初始资金: ${initial_balance:,.2f}")
    print(f"   最终收益: ${total_profit:,.2f}")
    print(f"   总收益率: {total_return:.2f}%")
    print(f"   总交易次数: {len(close_trades)}")
    
    # 多空交易统计
    long_trades = [t for t in close_trades if t['action'] == 'SELL_LONG']
    short_trades = [t for t in close_trades if t['action'] == 'BUY_COVER']
    
    print(f"   多单交易: {len(long_trades)}次")
    print(f"   空单交易: {len(short_trades)}次")
    
    if close_trades:
        profits = [t['profit'] for t in close_trades]
        win_rate = len([p for p in profits if p > 0]) / len(profits) * 100
        print(f"   胜率: {win_rate:.1f}%")
        
        if any(p > 0 for p in profits):
            avg_win = np.mean([p for p in profits if p > 0])
            avg_loss = np.mean([p for p in profits if p < 0]) if any(p < 0 for p in profits) else 0
            print(f"   平均盈利: ${avg_win:.2f}")
            print(f"   平均亏损: ${avg_loss:.2f}")
            
            # 多空分别统计
            if long_trades:
                long_profits = [t['profit'] for t in long_trades]
                long_win_rate = len([p for p in long_profits if p > 0]) / len(long_profits) * 100
                print(f"   多单胜率: {long_win_rate:.1f}%")
            
            if short_trades:
                short_profits = [t['profit'] for t in short_trades]
                short_win_rate = len([p for p in short_profits if p > 0]) / len(short_profits) * 100
                print(f"   空单胜率: {short_win_rate:.1f}%")
    
    return total_return, trades

def main():
    print("=" * 60)
    print("🔍 多空双向策略诊断测试")
    print("💡 支持做多和做空，根据趋势方向开仓")
    print("=" * 60)
    
    # 加载数据
    market_data = load_real_market_data()
    
    if not market_data:
        print("❌ 没有找到可用的市场数据")
        return
    
    print(f"📁 找到 {len(market_data)} 个数据集进行多空诊断")
    
    # 运行诊断测试
    all_results = []
    
    for data_name, prices in market_data.items():
        returns, trades = diagnostic_strategy_multidirectional(prices, data_name)
        all_results.append({
            'dataset': data_name,
            'returns': returns,
            'trades': len([t for t in trades if t['action'] in ['SELL_LONG', 'BUY_COVER']])
        })
    
    # 汇总诊断结果
    print(f"\n📈 多空诊断测试汇总:")
    print("=" * 60)
    
    for result in all_results:
        status = "✅" if -20 <= result['returns'] <= 100 else "❌"
        print(f"{status} {result['dataset']}: {result['returns']:.2f}% ({result['trades']}次交易)")
    
    if all_results:
        avg_return = np.mean([r['returns'] for r in all_results])
        print(f"\n🎯 多空诊断结论:")
        print(f"   平均收益率: {avg_return:.2f}%")
        
        if -10 <= avg_return <= 50:
            print("💡 多空策略基础逻辑正常")
            print("🚀 下一步：添加杠杆和加仓逻辑")
        else:
            print("⚠️ 多空策略逻辑需要调整")

if __name__ == "__main__":
    main()
