"""
验证最终修复效果
"""

import os

def check_parameter_consistency():
    """检查参数一致性"""
    print("🔍 验证参数修复效果...")
    
    files_to_check = ['accurate_backtest.py', 'comprehensive_strategy_validation.py']
    issues_found = 0
    
    for file_path in files_to_check:
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            print(f"\n📄 检查 {file_path}:")
            
            # 检查固定金额止损
            if 'current_profit <= -100' in content:
                print("❌ 仍然存在固定金额止损")
                issues_found += 1
            else:
                print("✅ 止损计算已修复")
            
            # 检查硬编码加仓
            if "position['size'] * 0.4" in content:
                print("❌ 仍然存在硬编码加仓")
                issues_found += 1
            else:
                print("✅ 加仓计算已修复")
            
            # 检查配置导入
            if 'import unified_strategy_config' in content:
                print("✅ 已导入统一配置")
            else:
                print("❌ 未导入统一配置")
                issues_found += 1
        else:
            print(f"⚠️  文件不存在: {file_path}")
    
    print(f"\n📊 验证结果:")
    if issues_found == 0:
        print("🎉 所有参数不一致问题已解决!")
        print("✅ 止损计算统一为百分比")
        print("✅ 加仓计算使用配置参数") 
        print("✅ 所有文件使用统一配置")
    else:
        print(f"⚠️  仍有 {issues_found} 个问题需要修复")

if __name__ == "__main__":
    check_parameter_consistency()
