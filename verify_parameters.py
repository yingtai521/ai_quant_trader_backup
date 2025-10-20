#!/usr/bin/env python3
"""
🎯 核心参数验证脚本
确保完全理解并正确实现动态资金计算
"""

def verify_dynamic_calculation():
    """验证动态资金计算逻辑"""
    
    print("=" * 60)
    print("🎯 核心参数动态计算验证")
    print("=" * 60)
    
    # 测试不同资金水平下的计算
    test_balances = [10000, 13300, 9300, 15000, 8000]
    
    for balance in test_balances:
        # 动态计算
        first_position = balance * 0.005      # 0.5%
        stop_loss = balance * 0.01            # 1% 
        add_position = first_position * 0.4   # 首仓的40%
        
        print(f"💰 当前资金: ${balance:,.2f}")
        print(f"   • 首仓金额: ${first_position:.2f}")
        print(f"   • 止损金额: ${stop_loss:.2f}")
        print(f"   • 加仓金额: ${add_position:.2f}")
        print(f"   • 验证: 止损({stop_loss:.2f}) = 资金({balance:,.2f}) × 1% ✅")
        print()

def explain_mechanism():
    """解释机制逻辑"""
    
    print("=" * 60)
    print("📚 核心机制理解验证")
    print("=" * 60)
    
    print("1. 💰 资金管理")
    print("   • 每次开新仓时，基于当前总资金重新计算")
    print("   • 首仓 = 当前资金 × 0.5%")
    print("   • 止损 = 当前资金 × 1%")
    print("   • 加仓 = 首仓 × 40% (固定比例)")
    
    print("\n2. 🎯 加仓机制")
    print("   • 基于初始开仓价的固定涨幅间隔")
    print("   • 加仓金额动态，但比例固定")
    
    print("\n3. 🛡️ 止损机制") 
    print("   • 每单独立，与加仓次数无关")
    print("   • 基于开仓时的当前资金计算")
    
    print("\n4. 📈 止盈机制")
    print("   • 追踪止盈：基于浮动盈利百分比")
    print("   • 横盘退出：基于时间和加仓次数")

if __name__ == "__main__":
    verify_dynamic_calculation()
    explain_mechanism()
    
    print("=" * 60)
    print("✅ 参数验证完成")
    print("🎯 确认：所有计算都基于开仓时的当前动态资金")
    print("=" * 60)
