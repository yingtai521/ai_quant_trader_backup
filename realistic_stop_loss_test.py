#!/usr/bin/env python3
"""
🎯 真实场景止损测试
基于实际仓位和杠杆的止损测试
"""

class RealisticStopLossTester:
    def __init__(self):
        self.initial_balance = 10000
        self.leverage = 100  # 100倍杠杆
        self.position_value = 50 * self.leverage  # 实际持仓价值 $5000
        self.stop_loss_amount = 100  # $100止损
    
    def calculate_realistic_pnl(self, entry_price, current_price, position_type='long'):
        """基于实际持仓价值的盈亏计算"""
        if position_type == 'long':
            pnl_percent = (current_price - entry_price) / entry_price
        else:  # short
            pnl_percent = (entry_price - current_price) / entry_price
        
        return pnl_percent * self.position_value
    
    def test_realistic_stop_loss(self):
        """真实场景止损测试"""
        print("🎯 真实场景止损测试 (100倍杠杆)")
        print(f"   持仓价值: ${self.position_value}")
        print(f"   止损金额: ${self.stop_loss_amount}")
        print("=" * 40)
        
        # 测试1: 多头止损
        print("\n🔧 测试1: 多头止损")
        entry_price = 100.0
        current_price = entry_price
        
        for i in range(10):
            current_price *= 0.995  # 每次下跌0.5%
            pnl = self.calculate_realistic_pnl(entry_price, current_price, 'long')
            print(f"   价格: {current_price:.2f} (-{((entry_price-current_price)/entry_price*100):.1f}%), 亏损: ${pnl:.2f}")
            
            if pnl <= -self.stop_loss_amount:
                print(f"   ✅ 触发止损! 亏损${pnl:.2f}")
                break
        else:
            print("   ❌ 未触发止损")
        
        # 测试2: 空单止损
        print("\n🔧 测试2: 空单止损")
        entry_price = 100.0
        current_price = entry_price
        
        for i in range(10):
            current_price *= 1.005  # 每次上涨0.5%
            pnl = self.calculate_realistic_pnl(entry_price, current_price, 'short')
            print(f"   价格: {current_price:.2f} (+{((current_price-entry_price)/entry_price*100):.1f}%), 亏损: ${pnl:.2f}")
            
            if pnl <= -self.stop_loss_amount:
                print(f"   ✅ 触发止损! 亏损${pnl:.2f}")
                break
        else:
            print("   ❌ 未触发止损")

if __name__ == "__main__":
    tester = RealisticStopLossTester()
    tester.test_realistic_stop_loss()
