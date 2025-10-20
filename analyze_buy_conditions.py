#!/usr/bin/env python3
"""
📈 分析多头策略条件
找出为什么没有BUY信号的原因
"""

def analyze_buy_conditions():
    print("🔍 分析多头策略条件")
    print("=" * 50)
    
    # 当前多头条件（从代码中提取）
    current_conditions = {
        "condition_1": {
            "description": "布林带下轨附近 + 波动率要求",
            "position_threshold": 0.3,      # current_position < 0.3
            "volatility_threshold": 0.2,    # volatility > 0.2%
            "confidence_base": 0.65
        },
        "condition_2": {
            "description": "布林带下轨 + 价格在均线上 + 波动率要求", 
            "position_threshold": 0.2,      # current_position < 0.2
            "price_condition": "price > sma",
            "volatility_threshold": 0.015,  # volatility > 0.015%
            "confidence": 0.7
        }
    }
    
    # 实际市场数据（从测试结果中观察）
    market_data = {
        "ADAUSDT": {"min_position": -0.48, "max_volatility": 0.30},
        "DOTUSDT": {"min_position": -0.59, "max_volatility": 0.05},
        "AVAXUSDT": {"min_position": -0.59, "max_volatility": 0.10},
        "LINKUSDT": {"min_position": -0.59, "max_volatility": 0.08},
        "UNIUSDT": {"min_position": 0.50, "max_volatility": 0.06},
        "XRPUSDT": {"min_position": -0.59, "max_volatility": 0.05},
        "DOGEUSDT": {"min_position": 0.50, "max_volatility": 0.03},
        "SOLUSDT": {"min_position": -0.56, "max_volatility": 0.13}
    }
    
    print("📊 当前多头条件分析:")
    for cond_name, cond in current_conditions.items():
        print(f"\n🎯 {cond_name}: {cond['description']}")
        print(f"   位置要求: < {cond['position_threshold']}")
        print(f"   波动率要求: > {cond['volatility_threshold']}%")
    
    print(f"\n📈 实际市场数据:")
    for symbol, data in market_data.items():
        meets_position = data["min_position"] < 0.3
        meets_volatility = data["max_volatility"] > 0.2
        print(f"   {symbol}: 位置{data['min_position']:.2f} {'✅' if meets_position else '❌'} | "
              f"波动率{data['max_volatility']:.2f}% {'✅' if meets_volatility else '❌'}")
    
    print(f"\n💡 问题诊断:")
    print("  1. 波动率阈值0.2%过高 - 实际市场很少达到")
    print("  2. 位置阈值0.3可能过严")
    print("  3. 两个条件需要同时满足，难度太大")
    
    print(f"\n🎯 建议修复:")
    print("  1. 降低波动率阈值: 0.2% → 0.02%")
    print("  2. 放宽位置阈值: 0.3 → 0.4") 
    print("  3. 或使用OR逻辑替代AND逻辑")

if __name__ == "__main__":
    analyze_buy_conditions()
