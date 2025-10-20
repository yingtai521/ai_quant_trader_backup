#!/usr/bin/env python3
"""
深度检查横盘退出机制在实际代码中的实现
"""

import re

def check_file_for_consolidation(filename):
    """检查文件中横盘退出相关的代码"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
        
        print(f"\n📁 检查文件: {filename}")
        print("-" * 40)
        
        # 查找相关参数
        patterns = {
            'max_pyramid': r'max_pyramid.*?=.*?(\d+)',
            'consolidation_start': r'consolidation_start_after.*?=.*?(\d+)', 
            'consolidation_exit': r'consolidation_exit_hours.*?=.*?(\d+)',
            'trailing_stop': r'trailing_stop.*?=.*?(0\.\d+)',
            'pyramid_levels': r'pyramid_levels.*?=.*?\[([^\]]+)\]'
        }
        
        found_anything = False
        for pattern_name, pattern in patterns.items():
            matches = re.findall(pattern, content, re.IGNORECASE)
            if matches:
                found_anything = True
                print(f"✅ {pattern_name}: {matches}")
        
        if not found_anything:
            print("❌ 未找到横盘退出相关参数")
            
        # 查找横盘退出逻辑
        consolidation_logic = re.findall(r'横盘退出|consolidation.*exit', content, re.IGNORECASE)
        if consolidation_logic:
            print(f"✅ 找到横盘退出逻辑: {consolidation_logic}")
        
        return found_anything
        
    except FileNotFoundError:
        print(f"❌ 文件不存在: {filename}")
        return False

# 检查主要策略文件
files_to_check = [
    "fixed_multi_coin_strategy_enhanced.py",
    "fixed_multi_coin_strategy.py", 
    "complete_leverage_strategy.py"
]

print("🔍 深度检查横盘退出机制实现")
print("=" * 50)

any_found = False
for file in files_to_check:
    if check_file_for_consolidation(file):
        any_found = True

if not any_found:
    print("\n⚠️  在所有检查的文件中均未找到横盘退出机制")
    print("💡 建议在策略中添加完整的横盘退出逻辑")
