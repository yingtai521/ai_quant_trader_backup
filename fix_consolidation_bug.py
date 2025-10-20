#!/usr/bin/env python3
"""
紧急修复横盘退出检查中的current_price未定义错误
"""

def fix_bug_in_file(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 修复check_consolidation_exit方法，添加current_price参数
    old_method = '''def check_consolidation_exit(self, position, current_time):
        """横盘退出检查 - 完全按照您的说明"""
        # 只有在加仓2次后才启动横盘退出
        if position['pyramid_count'] < self.consolidation_start_after:
            return None
            
        # 检查是否浮盈
        current_profit = self.calculate_position_profit(position, current_price)'''
    
    new_method = '''def check_consolidation_exit(self, position, current_price, current_time):
        """横盘退出检查 - 完全按照您的说明"""
        # 只有在加仓2次后才启动横盘退出
        if position['pyramid_count'] < self.consolidation_start_after:
            return None
            
        # 检查是否浮盈
        current_profit = self.calculate_position_profit(position, current_price)'''
    
    content = content.replace(old_method, new_method)
    
    # 保存修复后的文件
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"✅ 已修复 {filename} 中的横盘退出检查方法")

# 修复主策略文件
fix_bug_in_file('test_exact_strategy_fixed.py')
fix_bug_in_file('COMPLETE_DYNAMIC_STRATEGY.py')

print("🎉 所有错误已修复！现在可以继续回测")
