#!/usr/bin/env python3
"""
📊 检查窄幅震荡过滤问题
分析波动率过滤是否过于严格
"""

def analyze_volatility_filter():
    print("📊 窄幅震荡过滤分析")
    print("=" * 50)
    
    print("当前窄幅震荡过滤阈值: 0.02%")
    print("这意味着波动率低于0.02%的市场被完全过滤")
    print("")
    
    # 实际市场波动率范围
    market_volatilities = {
        "极端平静": "0.001% - 0.01%",
        "正常波动": "0.01% - 0.1%", 
        "中等波动": "0.1% - 0.5%",
        "高波动": "0.5% - 2%",
        "极端波动": "2%+"
    }
    
    print("📈 实际市场波动率分类:")
    for level, range_ in market_volatilities.items():
        print(f"   {level}: {range_}")
    
    print(f"\n💡 问题分析:")
    print(f"   当前阈值0.02%过滤掉了大部分'正常波动'市场")
    print(f"   实际市场中，0.01%-0.1%的波动率是最常见的")
    print(f"   我们的阈值正好卡在常见波动率区间的下限")
    
    print(f"\n🎯 建议解决方案:")
    print(f"   方案1: 降低窄幅震荡过滤阈值到 0.01%")
    print(f"   方案2: 完全移除窄幅震荡过滤，依靠其他条件控制")
    print(f"   方案3: 使用动态阈值，根据市场状态调整")

if __name__ == "__main__":
    analyze_volatility_filter()
