#!/usr/bin/env python3
"""
🐛 调试策略逻辑
检查每个条件判断的实际结果
"""

def debug_conditions():
    print("🐛 策略逻辑调试")
    print("=" * 50)
    
    # 模拟实际市场数据（基于我们观察到的）
    test_cases = [
        {"symbol": "ADAUSDT", "position": -0.48, "volatility": 0.01, "price_vs_sma": "above"},
        {"symbol": "DOTUSDT", "position": -0.59, "volatility": 0.02, "price_vs_sma": "above"}, 
        {"symbol": "AVAXUSDT", "position": -0.59, "volatility": 0.10, "price_vs_sma": "above"},
        {"symbol": "LINKUSDT", "position": -0.59, "volatility": 0.08, "price_vs_sma": "above"},
        {"symbol": "UNIUSDT", "position": 0.50, "volatility": 0.06, "price_vs_sma": "above"},
        {"symbol": "XRPUSDT", "position": -0.59, "volatility": 0.05, "price_vs_sma": "above"},
        {"symbol": "DOGEUSDT", "position": 0.50, "volatility": 0.03, "price_vs_sma": "above"},
        {"symbol": "SOLUSDT", "position": -0.56, "volatility": 0.13, "price_vs_sma": "above"}
    ]
    
    print("📋 测试每个币种的条件判断:")
    print("条件1: position < 0.4 AND volatility > 0.02")
    print("条件2: position < 0.3 AND price > sma AND volatility > 0.01")
    print("")
    
    for case in test_cases:
        symbol = case["symbol"]
        position = case["position"]
        volatility = case["volatility"]
        
        # 测试条件1
        cond1 = position < 0.4 and volatility > 0.02
        # 测试条件2 
        cond2 = position < 0.3 and case["price_vs_sma"] == "above" and volatility > 0.01
        
        print(f"🔍 {symbol}:")
        print(f"   位置: {position:.2f}, 波动率: {volatility:.2f}%")
        print(f"   条件1: {position:.2f} < 0.4 = {position < 0.4} | {volatility:.2f}% > 0.02% = {volatility > 0.02} → {cond1}")
        print(f"   条件2: {position:.2f} < 0.3 = {position < 0.3} | 价格>SMA = True | {volatility:.2f}% > 0.01% = {volatility > 0.01} → {cond2}")
        
        if cond1 or cond2:
            print(f"   ✅ 应该产生BUY信号")
        else:
            print(f"   ❌ 不满足BUY条件")
        print("")

if __name__ == "__main__":
    debug_conditions()
