"""
深度参数检查 - 发现具体问题
"""

import os
import re

def check_actual_parameter_usage():
    """检查参数实际使用情况"""
    print("🔍 深度参数使用检查")
    print("="*60)
    
    files_to_check = ['accurate_backtest.py', 'comprehensive_strategy_validation.py']
    
    for file_path in files_to_check:
        if not os.path.exists(file_path):
            print(f"❌ 文件不存在: {file_path}")
            continue
            
        print(f"\n📄 详细分析: {file_path}")
        print("-" * 40)
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            lines = content.split('\n')
        
        # 检查配置导入情况
        config_imported = 'import unified_strategy_config' in content
        print(f"配置导入: {'✅' if config_imported else '❌'}")
        
        # 查找所有使用配置的地方
        config_usage = [i+1 for i, line in enumerate(lines) if 'config.' in line]
        print(f"使用config次数: {len(config_usage)}")
        if config_usage:
            print(f"使用位置: 行{config_usage}")
        
        # 查找可能的硬编码数值
        hardcoded_patterns = [
            (r'=\s*10000\b', '硬编码初始资金'),
            (r'=\s*0\.005\b', '硬编码首仓比例'),
            (r'=\s*0\.4\b', '硬编码加仓比例'),
            (r'=\s*0\.01\b', '硬编码止损比例'),
            (r'=\s*100\b', '硬编码杠杆/金额'),
            (r'current_profit.*-.*100', '固定金额止损')
        ]
        
        hardcoded_found = []
        for pattern, description in hardcoded_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                # 找到匹配的行号
                line_no = content[:match.start()].count('\n') + 1
                hardcoded_found.append((line_no, description, match.group()))
        
        if hardcoded_found:
            print(f"🚨 发现硬编码参数: {len(hardcoded_found)} 处")
            for line_no, desc, code in hardcoded_found[:5]:  # 只显示前5个
                print(f"   行{line_no}: {desc} -> {code}")
        else:
            print("✅ 未发现明显的硬编码参数")
        
        # 检查未定义的变量使用
        undefined_vars = self.check_undefined_variables(content, file_path)
        if undefined_vars:
            print(f"⚠️  可能未定义的变量: {', '.join(undefined_vars)}")
        
        print(f"文件总行数: {len(lines)}")

    def check_undefined_variables(self, content, file_path):
        """检查可能未定义的变量"""
        # 常见的策略参数变量名
        strategy_vars = [
            'max_loss_amount', 'add_position_ratio', 'first_position_ratio',
            'leverage', 'max_loss_per_trade', 'initial_balance'
        ]
        
        undefined = []
        for var in strategy_vars:
            if var in content and f'self.{var}' not in content and f'config.{var}' not in content:
                # 检查是否在赋值语句的左侧
                if not re.search(rf'{var}\s*=', content):
                    undefined.append(var)
        
        return undefined

def check_config_file():
    """检查配置文件"""
    print(f"\n📋 检查配置文件:")
    print("-" * 40)
    
    if os.path.exists('unified_strategy_config.py'):
        with open('unified_strategy_config.py', 'r') as f:
            content = f.read()
        
        # 提取所有定义的参数
        defined_params = []
        for line in content.split('\n'):
            if '=' in line and not line.strip().startswith('#'):
                param = line.split('=')[0].strip()
                if param.isupper():  # 通常配置参数是大写的
                    defined_params.append(param)
        
        print(f"✅ 配置文件中定义的参数: {', '.join(defined_params)}")
        return defined_params
    else:
        print("❌ 配置文件不存在")
        return []

def main():
    """主检查函数"""
    print("🚨 深度参数问题诊断")
    print("="*60)
    
    checker = type('Checker', (), {})()
    checker.check_undefined_variables = check_undefined_variables.__get__(checker)
    
    # 检查配置文件
    defined_params = check_config_file()
    
    # 检查参数使用
    check_actual_parameter_usage()
    
    print(f"\n🎯 诊断总结:")
    print("主要问题: 配置已导入但未实际使用")
    print("可能原因:")
    print("  1. 代码中仍在使用硬编码数值")
    print("  2. 使用了未定义的实例变量")
    print("  3. 配置参数名称不匹配")
    print("\n💡 解决方案:")
    print("  需要将代码中的硬编码替换为 config.参数名")

if __name__ == "__main__":
    main()
