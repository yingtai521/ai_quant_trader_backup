#!/usr/bin/env python3
"""
🚨 修复版止损测试
解决正常行情和空单止损问题
"""

class FixedStopLossTester:
    def __init__(self):
        self.initial_balance = 10000
        self.position_size = 50  # 0.5%仓位
        self.stop_loss_amount = 100  # $100止损
    
    def calculate_pnl(self, entry_price, current_price, position_type='long'):
        """修复盈亏计算逻辑"""
        if position_type == 'long':
            return (current_price - entry_price) / entry_price * self.position_size
        else:  # short
            return (entry_price - current_price) / entry_price * self.position_size
    
    def test_normal_stop_loss_fixed(self):
        """修复的正常行情止损测试"""
        print("🔧 修复测试1: 正常行情止损")
        entry_price = 100.0
        
        # 模拟价格下跌
        current_price = entry_price
        for i in range(15):  # 增加测试步数
            current_price *= 0.99  # 每次下跌1%
            pnl = self.calculate_pnl(entry_price, current_price, 'long')
            print(f"    价格: {current_price:.2f}, 亏损: ${pnl:.2f}")
            if pnl <= -self.stop_loss_amount:
                print(f"    ✅ 触发止损! 亏损${pnl:.2f} ≥ ${self.stop_loss_amount}")
                return True
        print("    ❌ 仍未触发止损")
        return False
    
    def test_short_stop_loss_fixed(self):
        """修复的空单止损测试"""
        print("🔧 修复测试2: 空单止损")
        entry_price = 100.0
        
        # 模拟价格上涨（对空单不利）
        current_price = entry_price
        for i in range(10):
            current_price *= 1.02  # 每次上涨2%
            pnl = self.calculate_pnl(entry_price, current_price, 'short')
            print(f"    价格: {current_price:.2f}, 亏损: ${pnl:.2f}")
            if pnl <= -self.stop_loss_amount:
                print(f"    ✅ 空单触发止损! 亏损${pnl:.2f} ≥ ${self.stop_loss_amount}")
                return True
        print("    ❌ 空单止损未触发")
        return False
    
    def run_fixed_tests(self):
        print("🚨 运行修复版止损测试")
        print("=" * 50)
        
        tests_passed = 0
        if self.test_normal_stop_loss_fixed():
            tests_passed += 1
        if self.test_short_stop_loss_fixed():
            tests_passed += 1
            
        print("=" * 50)
        print(f"📊 修复测试结果: {tests_passed}/2 通过")

if __name__ == "__main__":
    tester = FixedStopLossTester()
    tester.run_fixed_tests()
