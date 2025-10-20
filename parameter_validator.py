"""
参数一致性验证脚本
用于确保所有代码文件中的策略参数一致
"""

import re
import os
from config import *

def validate_parameters():
    """验证所有参数的一致性"""
    print("🔍 开始参数一致性验证...")
    
    issues = []
    
    # 1. 验证止损参数
    expected_stop_loss = 1.0
    if RISK_CONFIG['stop_loss_percent'] != expected_stop_loss:
        issues.append(f"❌ 止损参数错误: 配置为{RISK_CONFIG['stop_loss_percent']}%，应为{expected_stop_loss}%")
    else:
        print("✅ 止损参数正确: 1%")
    
    # 2. 验证止盈参数
    expected_take_profit = {
        'level1_trigger': 3.0,
        'level1_drawdown': 20.0, 
        'level2_trigger': 7.0,
        'level2_drawdown': 25.0
    }
    
    for key, expected_value in expected_take_profit.items():
        actual_value = DYNAMIC_TAKE_PROFIT[key]
        if actual_value != expected_value:
            issues.append(f"❌ 止盈参数{key}错误: 配置为{actual_value}，应为{expected_value}")
        else:
            print(f"✅ 止盈参数{key}正确: {actual_value}")
    
    # 3. 验证杠杆参数
    expected_leverage = 100
    if EXCHANGE_CONFIG['leverage'] != expected_leverage:
        issues.append(f"❌ 杠杆参数错误: 配置为{EXCHANGE_CONFIG['leverage']}，应为{expected_leverage}")
    else:
        print("✅ 杠杆参数正确: 100倍")
    
    # 4. 验证首仓参数
    expected_initial_position = 0.5
    if RISK_CONFIG['initial_position_percent'] != expected_initial_position:
        issues.append(f"❌ 首仓参数错误: 配置为{RISK_CONFIG['initial_position_percent']}%，应为{expected_initial_position}%")
    else:
        print("✅ 首仓参数正确: 0.5%")
    
    # 5. 验证加仓参数
    expected_add_config = {
        'add_interval_percent': 0.2,
        'add_profit_ratio': 0.8,
        'max_add_count': 10,
        'stop_add_percent': 2.0
    }
    
    for key, expected_value in expected_add_config.items():
        actual_value = ADD_POSITION_CONFIG[key]
        if actual_value != expected_value:
            issues.append(f"❌ 加仓参数{key}错误: 配置为{actual_value}，应为{expected_value}")
        else:
            print(f"✅ 加仓参数{key}正确: {actual_value}")
    
    # 输出验证结果
    print("\n" + "="*50)
    if issues:
        print("❌ 发现参数不一致问题:")
        for issue in issues:
            print(f"  {issue}")
        return False
    else:
        print("✅ 所有参数验证通过！")
        return True

def check_code_consistency():
    """检查代码文件中的硬编码参数"""
    print("\n🔍 检查代码文件中的硬编码参数...")
    
    files_to_check = ['trade_engine.py', 'ai_strategy.py', 'entry_filters.py']
    hardcoded_issues = []
    
    for file in files_to_check:
        if os.path.exists(file):
            with open(file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查硬编码的止损值
            stop_loss_patterns = [
                r'stop_loss_percent\s*=\s*0\.75',
                r'stop_loss_percent\s*=\s*0.75',
                r'0\.75\s*\%',
                r'0.75\%'
            ]
            
            for pattern in stop_loss_patterns:
                if re.search(pattern, content, re.IGNORECASE):
                    hardcoded_issues.append(f"❌ {file} 中发现硬编码的0.75%止损")
                    break
            
            # 检查硬编码的止盈值
            old_take_profit_patterns = [
                r'4\s*\%',
                r'4\%',
                r'0\.15',
                r'0.15',
                r'15\s*\%',
                r'15\%'
            ]
            
            for pattern in old_take_profit_patterns:
                if re.search(pattern, content) and '15.' not in content:  # 避免误判
                    hardcoded_issues.append(f"❌ {file} 中发现硬编码的旧止盈参数")
                    break
    
    if hardcoded_issues:
        for issue in hardcoded_issues:
            print(issue)
        return False
    else:
        print("✅ 未发现硬编码参数问题")
        return True

if __name__ == "__main__":
    print("🤖 AI量化交易机器人参数验证")
    print("="*50)
    
    config_ok = validate_parameters()
    code_ok = check_code_consistency()
    
    if config_ok and code_ok:
        print("\n🎉 所有参数验证通过！系统可以安全运行。")
    else:
        print("\n⚠️ 请修复上述问题后再运行系统。")