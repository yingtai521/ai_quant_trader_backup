#!/usr/bin/env python3
"""
策略参数检查脚本 - 验证所有关键参数是否正确设置
"""

import re
import os

def check_file_params(filename):
    """检查文件中的参数设置"""
    if not os.path.exists(filename):
        print(f"❌ 文件不存在: {filename}")
        return False
    
    print(f"\n🔍 检查文件: {filename}")
    print("=" * 50)
    
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查关键参数
    params_to_check = {
        'first_position_ratio': '首仓比例 (应为0.005)',
        'max_loss_per_trade': '单笔最大亏损 (应为0.01)', 
        'leverage': '杠杆 (应为100)',
        'pyramid_levels': '加仓间隔',
        'trailing_stop_levels': '追踪止盈',
        'consolidation_start_after': '横盘退出启动条件'
    }
    
    all_correct = True
    
    for param, description in params_to_check.items():
        # 查找参数定义
        pattern = rf"{param}\s*=\s*([^\\n]+)"
        match = re.search(pattern, content)
        
        if match:
            value = match.group(1).strip()
            print(f"✅ {description}: {value}")
            
            # 验证关键参数值
            if param == 'first_position_ratio' and '0.005' not in value:
                print(f"   ⚠️  警告: 首仓比例应为0.005")
                all_correct = False
            elif param == 'max_loss_per_trade' and '0.01' not in value:
                print(f"   ⚠️  警告: 单笔最大亏损应为0.01")  
                all_correct = False
                
        else:
            print(f"❌ 未找到参数: {param}")
            all_correct = False
    
    # 检查动态资金管理
    if 'current_balance' in content and 'self.balance' in content:
        print("✅ 动态资金管理: 已实现")
    else:
        print("❌ 动态资金管理: 未找到")
        all_correct = False
    
    return all_correct

def main():
    print("🎯 策略参数完整性检查")
    print("=" * 60)
    
    files_to_check = [
        "test_exact_strategy_fixed.py",
        "COMPLETE_DYNAMIC_STRATEGY.py", 
        "fully_correct_strategy.py"
    ]
    
    all_files_ok = True
    
    for file in files_to_check:
        if os.path.exists(file):
            if not check_file_params(file):
                all_files_ok = False
        else:
            print(f"📝 文件不存在: {file} (将使用备份创建)")
    
    print("\n" + "=" * 60)
    if all_files_ok:
        print("🎉 所有参数检查通过！可以开始真实数据回测")
    else:
        print("⚠️  发现参数问题，需要修复后再进行回测")
    
    return all_files_ok

if __name__ == "__main__":
    main()
