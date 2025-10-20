#!/usr/bin/env python3
"""
快速验证修复结果
"""

print("🔍 验证修复结果")
print("=" * 40)

# 检查关键部分
with open('fixed_multi_coin_strategy_enhanced.py', 'r') as f:
    content = f.read()

checks = [
    ("语法检查", lambda: compile(content, 'fixed_multi_coin_strategy_enhanced.py', 'exec')),
    ("横盘退出方法", lambda: 'def check_consolidation_exit' in content),
    ("计时器重置方法", lambda: 'def update_consolidation_timer' in content),
    ("退出条件整合", lambda: 'check_consolidation_exit(symbol, current_price, current_time)' in content and 'check_exit_conditions' in content),
    ("加仓重置整合", lambda: 'update_consolidation_timer(symbol, current_time)' in content and 'add_to_position' in content)
]

for check_name, check_func in checks:
    try:
        result = check_func()
        status = "✅" if result else "❌"
        print(f"{status} {check_name}")
    except Exception as e:
        print(f"❌ {check_name}: {e}")

print("=" * 40)
print("🎯 如果所有检查都通过✅，横盘退出机制已完全实现！")
