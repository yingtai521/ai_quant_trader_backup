#!/usr/bin/env python3
"""
⚡ 快速验证修复效果
"""

def quick_test():
    print("⚡ 快速验证修复效果")
    print("=" * 40)
    
    # 测试新的多头条件
    test_cases = [
        {"position": 0.65, "volatility": 0.10, "desc": "ADAUSDT当前状况"},
        {"position": 0.55, "volatility": 0.05, "desc": "理想回调位置"},
        {"position": 0.75, "volatility": 0.12, "desc": "较高位置但有波动"},
        {"position": 0.45, "volatility": 0.08, "desc": "较低位置"}
    ]
    
    print("🔍 测试新多头条件:")
    for case in test_cases:
        position = case["position"]
        volatility = case["volatility"]
        
        # 新条件1
        cond1 = position < 0.6 and volatility > 0.005 and position < 0.8
        # 新条件2  
        cond2 = position < 0.7 and abs(position - 0.5) < 0.2 and volatility > 0.003
        # 新条件3
        cond3 = position > 0.5 and position < 0.9 and volatility > 0.01
        
        print(f"   {case['desc']}:")
        print(f"     位置:{position:.2f}, 波动率:{volatility:.2f}%")
        print(f"     条件1: {cond1}, 条件2: {cond2}, 条件3: {cond3}")
        if cond1 or cond2 or cond3:
            print(f"     🟢 会产生BUY信号!")
        else:
            print(f"     🔴 不会产生BUY信号")
        print()

if __name__ == "__main__":
    quick_test()
