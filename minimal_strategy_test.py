#!/usr/bin/env python3
"""
极简策略测试 - 验证最基本的开仓功能
"""

class MinimalStrategyTest:
    def __init__(self):
        self.test_cases = [
            {"volatility": 0.01, "confidence": 0.5, "expected": "应该交易"},
            {"volatility": 0.02, "confidence": 0.45, "expected": "应该交易"}, 
            {"volatility": 0.03, "confidence": 0.4, "expected": "应该交易"},
            {"volatility": 0.005, "confidence": 0.6, "expected": "被过滤(波动率低)"},
            {"volatility": 0.1, "confidence": 0.35, "expected": "被过滤(置信度低)"},
        ]
    
    def run_tests(self):
        print("🧪 极简策略逻辑测试")
        print("=" * 50)
        print("测试条件: 波动率阈值=0.02%, 置信度阈值=0.40")
        print("=" * 50)
        
        for i, test in enumerate(self.test_cases, 1):
            volatility = test["volatility"]
            confidence = test["confidence"]
            
            # 模拟策略逻辑
            if volatility < 0.02:
                result = "❌ 被过滤: 波动率不足"
            elif confidence < 0.40:
                result = "❌ 被过滤: 置信度不足" 
            else:
                result = "✅ 可以开仓"
            
            print(f"测试{i}: 波动率{volatility:.3f}%, 置信度{confidence:.1%} → {result}")
            print(f"     期望: {test['expected']}")
            print()

if __name__ == "__main__":
    tester = MinimalStrategyTest()
    tester.run_tests()
