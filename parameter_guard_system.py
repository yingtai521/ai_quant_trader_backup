"""
参数一致性守护系统
防止新增脚本引入参数不一致问题
"""

import os
import re
import ast

class ParameterGuard:
    def __init__(self):
        self.standard_patterns = {
            'stop_loss': [
                (r'stop_loss.*=.*100', '使用固定金额止损'),
                (r'current_profit.*<=.*-100', '使用固定金额止损条件'),
                (r'max_loss.*=.*\d+', '硬编码最大亏损')
            ],
            'add_position': [
                (r'add_position.*=.*0\.4', '硬编码加仓比例0.4'),
                (r'position_size.*=.*0\.005', '硬编码首仓比例0.005'),
                (r'scaling_amount.*=.*0\.\d+', '硬编码加仓金额')
            ],
            'leverage': [
                (r'leverage.*=.*\d+', '硬编码杠杆值'),
                (r'position_value.*/.*\d+', '硬编码杠杆计算')
            ]
        }
        
        self.allowed_config_files = [
            'strategy_config.py',
            'unified_strategy_config.py'
        ]
    
    def check_new_file(self, file_path):
        """检查新文件的参数一致性"""
        print(f"🔍 检查新文件: {file_path}")
        
        if not os.path.exists(file_path):
            print("❌ 文件不存在")
            return False
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        issues_found = []
        
        # 检查是否导入了配置
        if not any(config_file in content for config_file in self.allowed_config_files):
            issues_found.append("未导入统一参数配置")
        
        # 检查硬编码参数
        for param_type, patterns in self.standard_patterns.items():
            for pattern, description in patterns:
                if re.search(pattern, content):
                    issues_found.append(f"{param_type}: {description}")
        
        if issues_found:
            print(f"🚨 发现 {len(issues_found)} 个参数问题:")
            for issue in issues_found:
                print(f"   • {issue}")
            return False
        else:
            print("✅ 参数使用符合规范")
            return True
    
    def auto_fix_new_file(self, file_path):
        """自动修复新文件的参数问题"""
        print(f"🔧 自动修复: {file_path}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 添加配置导入
        if 'import strategy_config' not in content and 'import unified_strategy_config' not in content:
            content = 'import unified_strategy_config as config\n' + content
            print("✅ 已添加配置导入")
        
        # 修复硬编码止损
        content = re.sub(r'stop_loss.*=.*100', 'stop_loss = config.INITIAL_CAPITAL * config.MAX_LOSS_PER_TRADE', content)
        content = re.sub(r'current_profit.*<=.*-100', 'current_profit <= -stop_loss_amount', content)
        
        # 修复硬编码加仓
        content = re.sub(r'add_position.*=.*0\.4', 'add_position = current_position * config.ADD_POSITION_RATIO', content)
        content = re.sub(r'position_size.*=.*0\.005', 'position_size = config.INITIAL_CAPITAL * config.FIRST_POSITION_RATIO', content)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("✅ 自动修复完成")
    
    def create_file_template(self, file_type):
        """创建符合规范的文件模板"""
        templates = {
            'strategy': '''
"""
策略文件模板 - 符合参数一致性规范
"""

import unified_strategy_config as config

class NewStrategy:
    def __init__(self):
        # 使用统一配置，不要硬编码！
        self.initial_capital = config.INITIAL_CAPITAL
        self.leverage = config.LEVERAGE
        self.first_position_ratio = config.FIRST_POSITION_RATIO
        self.max_loss_per_trade = config.MAX_LOSS_PER_TRADE
        
    def calculate_position_size(self, current_balance):
        """计算仓位大小 - 使用配置参数"""
        return current_balance * self.first_position_ratio * self.leverage
    
    def calculate_stop_loss(self, current_balance):
        """计算止损 - 使用百分比"""
        return current_balance * self.max_loss_per_trade
    
    def calculate_add_position(self, current_position):
        """计算加仓 - 使用配置比例"""
        return current_position * config.ADD_POSITION_RATIO
''',
            'backtest': '''
"""
回测文件模板 - 符合参数一致性规范  
"""

import unified_strategy_config as config

class NewBacktest:
    def __init__(self):
        # 统一参数配置
        self.config = config
        
    def run_test(self):
        """运行测试"""
        position_size = config.INITIAL_CAPITAL * config.FIRST_POSITION_RATIO
        stop_loss_amount = config.INITIAL_CAPITAL * config.MAX_LOSS_PER_TRADE
        # ... 其他逻辑
'''
        }
        
        return templates.get(file_type, '# 模板文件\nimport unified_strategy_config as config\n')

# 使用示例
if __name__ == "__main__":
    guard = ParameterGuard()
    
    print("🛡️  参数一致性守护系统")
    print("="*50)
    
    # 检查当前目录的新Python文件
    python_files = [f for f in os.listdir('.') if f.endswith('.py') and f not in [
        'strategy_config.py', 'unified_strategy_config.py', 
        'parameter_guard_system.py', 'project_content_scanner.py'
    ]]
    
    for py_file in python_files[:3]:  # 只检查前3个
        guard.check_new_file(py_file)
    
    print(f"\n💡 创建新文件时使用:")
    print("   1. 导入 unified_strategy_config")
    print("   2. 使用 config.XXX 而不是硬编码")
    print("   3. 运行检查: python3 parameter_guard_system.py")
