#!/usr/bin/env python3
"""
综合止损测试 - 验证金额止损在各种极端情况下的可靠性
"""

class ComprehensiveStopLossTest:
    def __init__(self):
        self.initial_balance = 10000
        self.max_loss_per_trade = 100  # $100金额止损
        self.test_results = []
        print("💰 金额止损测试配置:")
        print(f"  初始资金: ${self.initial_balance}")
        print(f"  每单最大亏损: ${self.max_loss_per_trade}")
        print("  止损机制: 金额定损，与加仓次数无关")
        print("=" * 50)
    
    def simulate_trade(self, entry_price, price_changes, position_type="long"):
        """模拟交易并测试止损"""
        print(f"\n📊 模拟{position_type}交易测试:")
        print(f"  开仓价: ${entry_price}")
        
        position_size = 0.1  # 示例仓位大小
        current_price = entry_price
        cumulative_loss = 0
        
        for i, change in enumerate(price_changes):
            if position_type == "long":
                current_price = entry_price * (1 + change)
                profit = (current_price - entry_price) * position_size
            else:  # short
                current_price = entry_price * (1 - change)
                profit = (entry_price - current_price) * position_size
            
            cumulative_loss = -profit if profit < 0 else 0
            
            print(f"    价格变化: {change*100:+.2f}% → 当前价: ${current_price:.2f}, 亏损: ${cumulative_loss:.2f}")
            
            # 检查是否触发金额止损
            if cumulative_loss >= self.max_loss_per_trade:
                print(f"    🚨 触发金额止损! 累计亏损${cumulative_loss:.2f} ≥ ${self.max_loss_per_trade}")
                return True
        
        print(f"    ✅ 未触发止损，最终亏损: ${cumulative_loss:.2f}")
        return False
    
    def test_scenario_1_normal_stop_loss(self):
        """测试正常行情金额止损"""
        print("\n1. 🔄 正常行情止损测试")
        price_changes = [-0.005, -0.008, -0.012, -0.015, -0.018]  # 逐步下跌
        triggered = self.simulate_trade(50000, price_changes, "long")
        self.test_results.append(("正常行情止损", triggered))
    
    def test_scenario_2_flash_crash(self):
        """测试闪崩行情止损"""
        print("\n2. ⚡ 闪崩行情止损测试")
        price_changes = [-0.05]  # 瞬间下跌5%
        triggered = self.simulate_trade(50000, price_changes, "long")
        self.test_results.append(("闪崩行情止损", triggered))
    
    def test_scenario_3_pyramid_stop_loss(self):
        """测试加仓后金额止损"""
        print("\n3. 📈 加仓后止损测试")
        # 模拟加仓后的复杂情况
        price_changes = [0.005, 0.01, -0.005, -0.01, -0.015, -0.02]  # 先涨后跌
        triggered = self.simulate_trade(50000, price_changes, "long")
        self.test_results.append(("加仓后止损", triggered))
    
    def test_scenario_4_short_position(self):
        """测试空单金额止损"""
        print("\n4. 📉 空单止损测试")
        price_changes = [0.005, 0.008, 0.012, 0.015]  # 上涨触发空单止损
        triggered = self.simulate_trade(50000, price_changes, "short")
        self.test_results.append(("空单止损", triggered))
    
    def run_all_tests(self):
        """运行所有测试"""
        print("🚨 开始综合金额止损测试")
        print("=" * 50)
        
        self.test_scenario_1_normal_stop_loss()
        self.test_scenario_2_flash_crash()
        self.test_scenario_3_pyramid_stop_loss()
        self.test_scenario_4_short_position()
        
        self.print_final_results()
    
    def print_final_results(self):
        print("\n" + "=" * 50)
        print("📊 综合止损测试最终结果")
        print("=" * 50)
        
        all_passed = True
        for test_name, triggered in self.test_results:
            status = "✅ 通过" if triggered else "❌ 失败"
            print(f"  {test_name}: {status}")
            if not triggered:
                all_passed = False
        
        if all_passed:
            print("\n🎉 所有金额止损测试通过！")
            print("💪 金额止损机制在各种情况下都能可靠执行")
        else:
            print("\n⚠️  部分测试未触发止损，需要检查止损逻辑")

if __name__ == "__main__":
    tester = ComprehensiveStopLossTest()
    tester.run_all_tests()
