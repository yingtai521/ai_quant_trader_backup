#!/usr/bin/env python3
"""
紧急修复参数传递错误
修复check_consolidation_exit方法调用缺少current_time参数的问题
"""

def fix_parameter_errors():
    files_to_fix = ['test_exact_strategy_fixed.py', 'COMPLETE_DYNAMIC_STRATEGY.py']
    
    for filename in files_to_fix:
        print(f"🔧 修复 {filename}...")
        
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 修复check_exit_conditions方法中调用check_consolidation_exit的参数
        old_pattern = r'exit_reason = self\.check_consolidation_exit\(position, current_time\)'
        new_pattern = 'exit_reason = self.check_consolidation_exit(position, current_price, current_time)'
        
        content = content.replace(old_pattern, new_pattern)
        
        # 保存修复后的文件
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✅ {filename} 参数传递已修复")

if __name__ == "__main__":
    fix_parameter_errors()
    print("�� 所有参数传递错误已修复！")
