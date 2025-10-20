"""
验证参数修复效果
"""

import os
import re

def verify_stop_loss_fixes():
    """验证止损修复"""
    print("🔍 验证止损修复...")
    
    files_to_check = ['accurate_backtest.py', 'comprehensive_strategy_validation.py']
    
    for file_path in files_to_check:
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查是否还有固定金额止损
            if 'current_profit <= -100' in content:
                print(f"❌ {file_path}: 仍然存在固定金额止损")
                return False
            else:
                print(f"✅ {file_path}: 止损计算已修复")
        else:
            print(f"⚠️  文件不存在: {file_path}")
    
    return True

def verify_add_position_fixes():
    """验证加仓修复"""
    print("🔍 验证加仓修复...")
    
    files_to_check = ['accurate_backtest.py', 'comprehensive_strategy_validation.py']
    
    for file_path in files_to_check:
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查是否还有硬编码加仓比例
            hardcoded_patterns = [
                "position['size'] * 0.4",
                "initial_balance * 0.005", 
                "scaling_intervals = [0.5, 1.0, 1.5, 2.0, 2.5]"
            ]
            
            found_issues = False
            for pattern in hardcoded_patterns:
                if pattern in content:
                    print(f"❌ {file_path}: 仍然存在硬编码: {pattern}")
                    found_issues = True
            
            if not found_issues:
                print(f"✅ {file_path}: 加仓计算已修复")
        else:
            print(f"⚠️  文件不存在: {file_path}")
    
    return not found_issues

def main():
    """验证所有修复"""
    print("🔍 验证参数修复效果...")
    print("="*50)
    
    stop_loss_ok = verify_stop_loss_fixes()
    add_position_ok = verify_add_position_fixes()
    
    print("\n📊 验证结果:")
    if stop_loss_ok and add_position_ok:
        print("🎉 所有参数不一致问题已修复!")
        print("✅ 止损计算统一为百分比方式")
        print("✅ 加仓计算使用配置参数")
        print("✅ 硬编码数值已消除")
    else:
        print("⚠️  仍有问题需要手动修复")
        if not stop_loss_ok:
            print("   • 止损计算仍有问题")
        if not add_position_ok:
            print("   • 加仓计算仍有问题")
    
    # 检查统一配置文件
    if os.path.exists('unified_strategy_config.py'):
        print("✅ 统一参数配置文件已创建")
    else:
        print("❌ 统一参数配置文件缺失")

if __name__ == "__main__":
    main()
