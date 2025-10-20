#!/usr/bin/env python3
"""
深度分析策略逻辑 - 找出为什么没有交易
"""

def deep_analyze():
    filename = "fixed_multi_coin_strategy.py"
    
    print("🔍 深度分析策略逻辑")
    print("=" * 50)
    
    with open(filename, 'r') as f:
        content = f.read()
    
    # 分析信号生成逻辑
    print("📊 信号生成逻辑分析:")
    
    # 查找 generate_trading_signal 函数
    lines = content.split('\n')
    in_signal_function = False
    signal_function_lines = []
    
    for i, line in enumerate(lines):
        if 'def generate_trading_signal' in line:
            in_signal_function = True
            print(f"找到信号生成函数 (第{i+1}行)")
            continue
        
        if in_signal_function:
            if line.strip() and not line.startswith(' ') and not line.startswith('def'):
                in_signal_function = False
            else:
                signal_function_lines.append((i+1, line))
    
    # 分析信号生成的关键条件
    print("\n🎯 信号生成关键条件:")
    conditions_found = []
    
    for line_num, line in signal_function_lines:
        if any(keyword in line for keyword in ['if', 'elif', 'return']):
            conditions_found.append((line_num, line.strip()))
    
    for line_num, condition in conditions_found[:10]:  # 显示前10个条件
        print(f"  第{line_num}行: {condition}")
    
    # 分析窄幅震荡过滤
    print("\n🛑 窄幅震荡过滤分析:")
    narrow_market_conditions = []
    for line_num, line in signal_function_lines:
        if 'volatility' in line and ('<' in line or '>' in line):
            narrow_market_conditions.append((line_num, line.strip()))
    
    for line_num, condition in narrow_market_conditions:
        print(f"  第{line_num}行: {condition}")
    
    # 分析实际市场数据匹配
    print("\n�� 实际市场数据匹配分析:")
    print("  实际市场波动率: 0.01-0.09% (从测试日志观察)")
    print("  当前波动率阈值: 0.02%")
    print("  匹配情况: 大部分时间波动率 > 0.02%，应该产生交易")
    
    print("\n💡 分析结论:")
    print("  如果参数修改已生效但仍然0交易，可能的原因:")
    print("  1. 还有其他隐藏的过滤条件")
    print("  2. 置信度计算逻辑有问题")
    print("  3. 布林带位置条件过于严格")
    print("  4. 数据获取或计算有问题")

if __name__ == "__main__":
    deep_analyze()
