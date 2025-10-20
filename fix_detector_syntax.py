"""
修复智能检测器的语法错误
"""

def fix_smart_detector():
    """修复智能检测器的语法"""
    print("🔧 修复智能检测器语法错误...")
    
    fixed_content = '''"""
智能参数检测器 - 忽略日志和注释中的数字
修复版 - 无语法错误
"""

import os
import re

def is_comment_or_log(line):
    """判断一行是否是注释或日志"""
    line_stripped = line.strip()
    
    # 注释
    if line_stripped.startswith('#'):
        return True
    
    # 日志语句
    log_keywords = ['logger.', 'print(', 'log.', 'debug', 'info', 'warning', 'error']
    if any(keyword in line for keyword in log_keywords):
        return True
    
    # 字符串中的数字（通常在日志中）- 修复语法
    if re.search(r'[\'\"].*\\d+.*[\'\"]', line):
        return True
    
    return False

def smart_check_hardcoded(file_path):
    """智能检查硬编码"""
    if not os.path.exists(file_path):
        return []
    
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    hardcoded_issues = []
    param_patterns = [
        (r'=\\s*10000\\b', '硬编码初始资金'),
        (r'=\\s*0\\.005\\b', '硬编码首仓比例'),
        (r'=\\s*0\\.4\\b', '硬编码加仓比例'),
        (r'=\\s*0\\.01\\b', '硬编码止损比例'),
        (r'=\\s*100\\b', '硬编码杠杆')
    ]
    
    for i, line in enumerate(lines, 1):
        # 跳过注释和日志行
        if is_comment_or_log(line):
            continue
            
        # 检查参数赋值
        for pattern, description in param_patterns:
            if re.search(pattern, line) and 'config.' not in line:
                hardcoded_issues.append(f'{file_path}第{i}行: {description}')
    
    return hardcoded_issues

def main():
    print("🔍 智能参数检测器")
    print("="*50)
    
    files_to_check = ['accurate_backtest.py', 'comprehensive_strategy_validation.py']
    all_issues = []
    
    for file in files_to_check:
        issues = smart_check_hardcoded(file)
        all_issues.extend(issues)
        
        print(f"\\n📄 {file}:")
        if issues:
            for issue in issues:
                print(f"  🚨 {issue}")
        else:
            print("  ✅ 未发现真正的硬编码问题")
    
    print(f"\\n🎯 检测结果: {'🚨 发现问题' if all_issues else '✅ 所有问题已解决'}")

if __name__ == "__main__":
    main()
'''
    
    with open('smart_parameter_detector.py', 'w', encoding='utf-8') as f:
        f.write(fixed_content)
    
    print("✅ 智能检测器语法已修复")

if __name__ == "__main__":
    fix_smart_detector()
