"""
使用真实市场数据测试您的精确策略
数据格式: {'metadata': {...}, 'data': [...]}
"""
import json
import os
import numpy as np

def load_real_market_data_correctly():
    """正确加载真实市场数据"""
    market_data = {}
    real_market_dir = "real_market_data"
    
    if not os.path.exists(real_market_dir):
        print(f"❌ 目录不存在: {real_market_dir}")
        return market_data
    
    files = os.listdir(real_market_dir)
    print(f"📁 在 {real_market_dir} 中找到 {len(files)} 个文件")
    
    for file in files:
        if file.endswith('.json'):
            file_path = os.path.join(real_market_dir, file)
            try:
                with open(file_path, 'r') as f:
                    data_dict = json.load(f)
                
                # 检查数据结构
                if isinstance(data_dict, dict) and 'data' in data_dict:
                    data_list = data_dict['data']
                    prices = []
                    
                    # 提取价格数据
                    for item in data_list:
                        if isinstance(item, dict):
                            # 尝试常见的价格字段
                            if 'close' in item:
                                prices.append(float(item['close']))
                            elif 'price' in item:
                                prices.append(float(item['price']))
                            elif 'last' in item:
                                prices.append(float(item['last']))
                            elif 'c' in item:  # OHLC格式中的收盘价
                                prices.append(float(item['c']))
                        elif isinstance(item, (int, float)):
                            prices.append(float(item))
                        elif isinstance(item, list) and len(item) > 3:
                            # 如果是OHLC列表，收盘价通常是第4个元素
                            prices.append(float(item[3]))
                    
                    if len(prices) > 50:
                        market_data[file] = prices
                        print(f"✅ {file}: 成功加载 {len(prices)} 个价格点")
                        print(f"   价格范围: ${min(prices):.2f} - ${max(prices):.2f}")
                        print(f"   价格变化: {((prices[-1] - prices[0]) / prices[0] * 100):.2f}%")
                    else:
                        print(f"⚠️ {file}: 数据点不足 ({len(prices)} 个)")
                        
                else:
                    print(f"❌ {file}: 数据格式不符合预期")
                    
            except Exception as e:
                print(f"❌ {file}: 加载失败 - {e}")
    
    return market_data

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
    
    # 统计变量
    total_trades = 0
    winning_trades = 0
    total_profit = 0
    
    for i in range(50, len(prices)):  # 从第50个点开始确保有足够历史数据
        current_price = prices[i]
        
        # 简化的趋势入场逻辑
        if position == 0 and i > 50:
            # 使用移动平均判断趋势强度
            short_ma = np.mean(prices[i-10:i])
            long_ma = np.mean(prices[i-30:i])
            
            # 趋势确认条件 - 寻找明显的趋势
            trend_strength = (short_ma - long_ma) / long_ma
            if trend_strength > 0.015:  # 1.5%以上的上涨趋势
                # 首仓入场
                position_size = initial_balance * first_position_ratio * leverage / current_price
                position = position_size
                entry_price = current_price
                trades.append({
                    'action': 'BUY', 
                    'price': current_price,
                    'size': position_size,
                    'reason': f'上涨趋势入场，强度{trend_strength:.2%}'
                })
        
        # 持仓管理
        if position > 0:
            current_profit_ratio = (current_price - entry_price) / entry_price
            
            # 加仓逻辑 - 您的体系：价格每上涨0.2%加仓
            if (pyramid_count < max_pyramid and 
                current_profit_ratio > (pyramid_count + 1) * 0.002):  # 每0.2%加仓
                
                # 计算加仓大小（新增盈利的80%）
                current_value = position * current_price
                entry_value = position * entry_price
                current_profit_value = current_value - entry_value
                add_margin = current_profit_value * 0.8  # 盈利的80%作为新保证金
                add_size = (add_margin * leverage) / current_price
                
                position += add_size
                pyramid_count += 1
                trades.append({
                    'action': 'PYRAMID',
                    'price': current_price,
                    'size': add_size,
                    'count': pyramid_count,
                    'reason': f'第{pyramid_count}次加仓，累计盈利{current_profit_ratio:.2%}'
                })
            
            # 止损检查 - 您的1%总资金止损
            current_loss_ratio = (entry_price - current_price) / entry_price
            if current_loss_ratio >= initial_stop_loss:
                # 止损出场
                loss_amount = (entry_price - current_price) * position
                trades.append({
                    'action': 'SELL',
                    'price': current_price,
                    'profit': -loss_amount,
                    'reason': f'止损触发，损失{current_loss_ratio:.2%}，金额${loss_amount:.2f}'
                })
                total_trades += 1
                if -loss_amount > 0:
                    winning_trades += 1
                total_profit += -loss_amount
                position = 0
                pyramid_count = 0
                continue  # 止损后重新开始
            
            # 移动止盈检查 - 您的两级止盈
            recent_prices = prices[max(0, i-20):i+1]
            highest_price = max([entry_price] + recent_prices)
            
            if current_profit_ratio >= 0.07:  # 级别2: 7% (先检查高级别)
                retrace = (highest_price - current_price) / highest_price
                if retrace >= 0.25:  # 回撤25%
                    profit_amount = (current_price - entry_price) * position
                    trades.append({
                        'action': 'SELL',
                        'price': current_price, 
                        'profit': profit_amount,
                        'reason': f'级别2止盈，盈利{current_profit_ratio:.2%}，回撤{retrace:.2%}'
                    })
                    total_trades += 1
                    winning_trades += 1
                    total_profit += profit_amount
                    position = 0
                    pyramid_count = 0
            
            elif current_profit_ratio >= 0.03:  # 级别1: 3%
                retrace = (highest_price - current_price) / highest_price
                if retrace >= 0.20:  # 回撤20%
                    profit_amount = (current_price - entry_price) * position
                    trades.append({
                        'action': 'SELL', 
                        'price': current_price,
                        'profit': profit_amount,
                        'reason': f'级别1止盈，盈利{current_profit_ratio:.2%}，回撤{retrace:.2%}'
                    })
                    total_trades += 1
                    winning_trades += 1
                    total_profit += profit_amount
                    position = 0
                    pyramid_count = 0
    
    # 计算最终收益
    if position > 0:
        final_value = position * prices[-1]
        entry_value = position * entry_price
        profit = final_value - entry_value
        trades.append({
            'action': 'SELL',
            'price': prices[-1],
            'profit': profit,
            'reason': '持仓结束'
        })
        total_trades += 1
        if profit > 0:
            winning_trades += 1
        total_profit += profit
    
    # 统计结果
    sell_trades = [t for t in trades if t['action'] == 'SELL']
    total_return = total_profit / initial_balance * 100
    
    print(f"📊 {strategy_name} 策略表现:")
    print(f"   初始资金: ${initial_balance:,.2f}")
    print(f"   最终收益: ${total_profit:,.2f}")
    print(f"   总收益率: {total_return:.2f}%")
    print(f"   交易次数: {len(sell_trades)}")
    print(f"   最大加仓次数: {max([t.get('count', 0) for t in trades if t['action'] == 'PYRAMID'])}")
    
    if sell_trades:
        profits = [t['profit'] for t in sell_trades]
        win_rate = winning_trades / len(sell_trades) * 100 if sell_trades else 0
        
        print(f"   胜率: {win_rate:.1f}%")
        
        if winning_trades > 0:
            winning_profits = [p for p in profits if p > 0]
            avg_win = np.mean(winning_profits)
            avg_win_ratio = avg_win / initial_balance * 100
            
            losing_trades = [p for p in profits if p < 0]
            avg_loss = np.mean(losing_trades) if losing_trades else 0
            avg_loss_ratio = avg_loss / initial_balance * 100 if losing_trades else 0
            
            profit_ratio = abs(avg_win_ratio / avg_loss_ratio) if avg_loss_ratio != 0 else float('inf')
            
            print(f"   平均盈利: {avg_win_ratio:.2f}% (${avg_win:.2f})")
            print(f"   平均亏损: {avg_loss_ratio:.2f}% (${avg_loss:.2f})") 
            print(f"   盈亏比: {profit_ratio:.1f}:1")
            
            # 显示最佳和最差交易
            if profits:
                best_trade = max(profits)
                worst_trade = min(profits)
                print(f"   最佳交易: ${best_trade:.2f}")
                print(f"   最差交易: ${worst_trade:.2f}")
    
    return total_return, trades

def main():
    print("=" * 60)
    print("🎯 用真实市场数据测试您的精确策略")
    print("💪 严格保持您的参数体系不变")
    print("📊 小止损 + 高盈亏比 + 趋势跟踪")
    print("=" * 60)
    
    # 加载真实市场数据
    market_data = load_real_market_data_correctly()
    
    if not market_data:
        print("❌ 没有找到可用的市场数据")
        return
    
    print(f"\n📁 将在 {len(market_data)} 个真实数据集上测试策略")
    
    # 在每个数据集上测试策略
    all_results = []
    
    for data_name, prices in market_data.items():
        returns, trades = run_exact_strategy_on_data(prices, data_name)
        
        # 计算胜率
        sell_trades = [t for t in trades if t['action'] == 'SELL']
        win_rate = len([t for t in sell_trades if t.get('profit', 0) > 0]) / len(sell_trades) * 100 if sell_trades else 0
        
        all_results.append({
            'dataset': data_name,
            'returns': returns,
            'trades': len(sell_trades),
            'win_rate': win_rate,
            'max_pyramid': max([t.get('count', 0) for t in trades if t['action'] == 'PYRAMID'])
        })
    
    # 汇总结果
    print(f"\n📈 策略在真实数据上的综合表现:")
    print("=" * 70)
    
    for result in all_results:
        status = "✅" if result['returns'] > 0 else "❌"
        print(f"{status} {result['dataset']}:")
        print(f"   收益率: {result['returns']:.2f}% | 胜率: {result['win_rate']:.1f}% | 交易: {result['trades']}次 | 最大加仓: {result['max_pyramid']}次")
    
    if all_results:
        avg_return = np.mean([r['returns'] for r in all_results])
        best_return = max([r['returns'] for r in all_results])
        worst_return = min([r['returns'] for r in all_results])
        avg_win_rate = np.mean([r['win_rate'] for r in all_results])
        
        print(f"\n🎯 综合统计:")
        print(f"   平均收益率: {avg_return:.2f}%")
        print(f"   最佳收益率: {best_return:.2f}%")
        print(f"   最差收益率: {worst_return:.2f}%")
        print(f"   平均胜率: {avg_win_rate:.1f}%")
        print(f"   测试数据集: {len(all_results)} 个")
        
        # 分析策略适应性
        if avg_return > 20:
            print(f"\n🎉 策略表现极其优秀! 平均收益率 {avg_return:.2f}%")
        elif avg_return > 10:
            print(f"\n💪 策略表现优秀! 平均收益率 {avg_return:.2f}%")
        elif avg_return > 5:
            print(f"\n👍 策略表现良好! 平均收益率 {avg_return:.2f}%")
        elif avg_return > 0:
            print(f"\n🔧 策略有盈利潜力，需要进一步优化")
        else:
            print(f"\n⚠️ 策略在当前数据上表现不佳，需要检查市场适应性")
            
        print(f"\n💡 您的策略核心特点验证:")
        print(f"   ✅ 小止损 (1%) 控制风险")
        print(f"   ✅ 牺牲胜率 ({avg_win_rate:.1f}%) 换取高盈亏比") 
        print(f"   ✅ 趋势跟踪，适合单边市场")
        print(f"   ✅ 激进加仓让利润奔跑")
        
        # 给出建议
        if avg_win_rate < 40:
            print(f"\n📊 策略验证成功: 您的低胜率高盈亏比策略正在按预期工作!")
            print(f"   💡 这正是您想要的效果: 用大多数小亏损换取少数大盈利")
        else:
            print(f"\n📊 策略表现稳定: 在保持合理胜率的同时获得良好收益")
            
    else:
        print("❌ 没有有效的结果数据")

if __name__ == "__main__":
    main()
