"""
用新收集的数据测试您的精确策略
严格保持您的参数体系不变
"""
import json
import os
import numpy as np

def load_all_market_data():
    """加载所有新收集的市场数据"""
    data_files = []
    market_data = {}
    
    real_market_dir = "real_market_data"
    if os.path.exists(real_market_dir):
        for file in os.listdir(real_market_dir):
            if file.endswith('.json'):
                try:
                    with open(os.path.join(real_market_dir, file), 'r') as f:
                        data = json.load(f)
                        if isinstance(data, list) and len(data) > 0:
                            # 提取价格数据
                            prices = []
                            for item in data:
                                if isinstance(item, dict):
                                    if 'close' in item:
                                        prices.append(item['close'])
                                    elif 'price' in item:
                                        prices.append(item['price'])
                                elif isinstance(item, (int, float)):
                                    prices.append(item)
                            
                            if len(prices) > 100:  # 只使用足够长的数据
                                market_data[file] = prices
                                data_files.append((file, len(prices)))
                                print(f"✅ {file}: {len(prices)} 个价格点")
                except Exception as e:
                    print(f"❌ {file}: 加载失败 - {e}")
    
    return market_data, data_files

def run_exact_strategy_on_data(prices, strategy_name="BTC"):
    """在单个数据集上运行您的精确策略"""
    print(f"\n🎯 在 {strategy_name} 上测试您的精确策略...")
    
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
    
    for i in range(50, len(prices)):  # 从第50个点开始确保有足够历史数据
        current_price = prices[i]
        
        # 简化的趋势入场逻辑
        if position == 0 and i > 50:
            # 使用简单的移动平均判断趋势
            short_ma = np.mean(prices[i-10:i])
            long_ma = np.mean(prices[i-30:i])
            
            # 趋势确认条件
            if short_ma > long_ma * 1.01:  # 1%以上的趋势
                # 首仓入场
                position_size = initial_balance * first_position_ratio * leverage / current_price
                position = position_size
                entry_price = current_price
                trades.append({
                    'action': 'BUY', 
                    'price': current_price,
                    'size': position_size,
                    'reason': '趋势入场'
                })
        
        # 持仓管理
        if position > 0:
            current_profit = (current_price - entry_price) / entry_price
            
            # 加仓逻辑 - 您的体系
            if (pyramid_count < max_pyramid and 
                current_profit > (pyramid_count + 1) * 0.002):  # 每0.2%加仓
                
                # 计算加仓大小（新增盈利的80%）
                current_value = position * current_price
                entry_value = position * entry_price
                current_profit_value = current_value - entry_value
                add_size = (current_profit_value * 0.8 * leverage) / current_price
                
                position += add_size
                pyramid_count += 1
                trades.append({
                    'action': 'PYRAMID',
                    'price': current_price,
                    'size': add_size,
                    'count': pyramid_count
                })
            
            # 止损检查 - 您的1%总资金止损
            current_loss = (entry_price - current_price) / entry_price
            if current_loss >= initial_stop_loss:
                # 止损出场
                trades.append({
                    'action': 'SELL',
                    'price': current_price,
                    'profit': (current_price - entry_price) * position,
                    'reason': f'止损触发，损失{current_loss:.2%}'
                })
                position = 0
                pyramid_count = 0  # 修复：重置加仓计数
            
            # 移动止盈检查 - 您的两级止盈
            highest_price = max(entry_price, max(prices[max(0, i-20):i] if i > 20 else [entry_price]))
            
            if current_profit >= 0.03:  # 级别1: 3%
                retrace = (highest_price - current_price) / highest_price
                if retrace >= 0.20:  # 回撤20%
                    trades.append({
                        'action': 'SELL', 
                        'price': current_price,
                        'profit': (current_price - entry_price) * position,
                        'reason': f'级别1止盈，盈利{current_profit:.2%}，回撤{retrace:.2%}'
                    })
                    position = 0
                    pyramid_count = 0
            
            if current_profit >= 0.07:  # 级别2: 7%
                retrace = (highest_price - current_price) / highest_price
                if retrace >= 0.25:  # 回撤25%
                    trades.append({
                        'action': 'SELL',
                        'price': current_price, 
                        'profit': (current_price - entry_price) * position,
                        'reason': f'级别2止盈，盈利{current_profit:.2%}，回撤{retrace:.2%}'
                    })
                    position = 0
                    pyramid_count = 0
    
    # 计算最终收益
    if position > 0:
        final_value = position * prices[-1]
        profit = final_value - (position * entry_price)
        trades.append({
            'action': 'SELL',
            'price': prices[-1],
            'profit': profit,
            'reason': '持仓结束'
        })
    else:
        final_value = 0
    
    # 统计结果
    sell_trades = [t for t in trades if t['action'] == 'SELL']
    total_profit = sum([t.get('profit', 0) for t in sell_trades])
    total_return = total_profit / initial_balance * 100
    
    print(f"📊 {strategy_name} 策略表现:")
    print(f"   初始资金: ${initial_balance:,.2f}")
    print(f"   最终收益: ${total_profit:,.2f}")
    print(f"   总收益率: {total_return:.2f}%")
    print(f"   交易次数: {len(sell_trades)}")
    
    if sell_trades:
        profits = [t['profit'] for t in sell_trades]
        winning_trades = [p for p in profits if p > 0]
        win_rate = len(winning_trades) / len(profits) * 100 if profits else 0
        
        if winning_trades:
            avg_win = np.mean(winning_trades)
            avg_win_ratio = avg_win / initial_balance * 100
            losing_trades = [p for p in profits if p < 0]
            avg_loss = np.mean(losing_trades) if losing_trades else 0
            avg_loss_ratio = avg_loss / initial_balance * 100 if losing_trades else 0
            
            profit_ratio = abs(avg_win_ratio / avg_loss_ratio) if avg_loss_ratio != 0 else float('inf')
            
            print(f"   胜率: {win_rate:.1f}%")
            print(f"   平均盈利: {avg_win_ratio:.2f}%")
            print(f"   平均亏损: {avg_loss_ratio:.2f}%") 
            print(f"   盈亏比: {profit_ratio:.1f}:1")
    
    return total_return, trades

def main():
    print("=" * 60)
    print("🎯 用新数据测试您的精确策略")
    print("💪 严格保持您的参数体系不变")
    print("📊 小止损 + 高盈亏比 + 趋势跟踪")
    print("=" * 60)
    
    # 加载所有市场数据
    market_data, data_files = load_all_market_data()
    
    if not market_data:
        print("❌ 没有找到可用的市场数据")
        return
    
    print(f"\n📁 找到 {len(market_data)} 个市场数据集")
    
    # 在每个数据集上测试策略
    all_results = []
    
    for data_name, prices in market_data.items():
        returns, trades = run_exact_strategy_on_data(prices, data_name)
        all_results.append({
            'dataset': data_name,
            'returns': returns,
            'trades': len([t for t in trades if t['action'] == 'SELL'])
        })
    
    # 汇总结果
    print(f"\n📈 策略综合表现汇总:")
    print("=" * 50)
    
    for result in all_results:
        status = "✅" if result['returns'] > 0 else "❌"
        print(f"{status} {result['dataset']}: {result['returns']:.2f}% ({result['trades']}次交易)")
    
    if all_results:
        avg_return = np.mean([r['returns'] for r in all_results])
        best_return = max([r['returns'] for r in all_results])
        worst_return = min([r['returns'] for r in all_results])
        
        print(f"\n🎯 综合统计:")
        print(f"   平均收益率: {avg_return:.2f}%")
        print(f"   最佳收益率: {best_return:.2f}%")
        print(f"   最差收益率: {worst_return:.2f}%")
        print(f"   测试数据集: {len(all_results)} 个")
        
        # 分析策略适应性
        if avg_return > 5:
            print(f"\n💪 策略表现良好! 平均收益率 {avg_return:.2f}%")
        elif avg_return > 0:
            print(f"\n🔧 策略有盈利潜力，需要进一步优化")
        else:
            print(f"\n⚠️ 策略在当前数据上表现不佳，需要检查市场适应性")
    else:
        print("❌ 没有有效的结果数据")

if __name__ == "__main__":
    main()
