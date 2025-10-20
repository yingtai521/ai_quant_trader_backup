#!/usr/bin/env python3
"""
策略逻辑调试器 - 检查策略是否真的在执行交易逻辑
"""

def debug_strategy_logic():
    filename = "fixed_multi_coin_strategy.py"
    
    print("🐛 策略逻辑调试")
    print("=" * 50)
    
    with open(filename, 'r') as f:
        content = f.read()
    
    # 检查关键函数是否存在
    key_functions = [
        'generate_trading_signal',
        'should_enter_trade', 
        'execute_trade',
        'check_stop_loss'
    ]
    
    print("🔍 检查关键函数:")
    for func in key_functions:
        if func in content:
            print(f"  ✅ {func} - 存在")
        else:
            print(f"  ❌ {func} - 缺失")
    
    # 检查交易执行逻辑
    print("\n🔍 检查交易执行逻辑:")
    if 'signal in [\'buy\', \'sell\']' in content:
        print("  ✅ 找到信号判断逻辑")
        
        # 提取相关代码段
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if 'signal in [\'buy\', \'sell\']' in line:
                print(f"    第{i+1}行: {line.strip()}")
                # 打印后续几行
                for j in range(1, 6):
                    if i+j < len(lines):
                        print(f"    第{i+j+1}行: {lines[i+j].strip()}")
                break
    else:
        print("  ❌ 未找到信号判断逻辑")
    
    # 检查是否真的有交易执行代码
    print("\n🔍 检查交易执行代码:")
    trade_keywords = ['order', 'trade', 'execute', 'position', 'buy', 'sell']
    found_trade_code = False
    
    for keyword in trade_keywords:
        if f' {keyword} ' in content or f'.{keyword}' in content:
            found_trade_code = True
            break
    
    if found_trade_code:
        print("  ✅ 找到交易相关代码")
    else:
        print("  ❌ 未找到交易执行代码 - 可能策略只是模拟，没有实际交易")

if __name__ == "__main__":
    debug_strategy_logic()
