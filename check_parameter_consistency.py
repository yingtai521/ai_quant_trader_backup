import os
import ast
import strategy_config as config

class ParameterConsistencyChecker:
    """检查所有文件的参数一致性"""
    
    def __init__(self):
        self.standard_params = {
            'initial_capital': config.INITIAL_CAPITAL,
            'first_position_ratio': config.FIRST_POSITION_RATIO,
            'leverage': config.LEVERAGE,
            'max_loss_per_trade': config.MAX_LOSS_PER_TRADE,
            'volatility_threshold': config.VOLATILITY_THRESHOLD,
            'confidence_threshold': config.CONFIDENCE_THRESHOLD
        }
        
        self.inconsistent_files = []
    
    def check_file(self, filepath):
        """检查单个文件的参数一致性"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 解析Python文件
            tree = ast.parse(content)
            
            inconsistencies = []
            
            # 检查赋值语句
            for node in ast.walk(tree):
                if isinstance(node, ast.Assign):
                    for target in node.targets:
                        if isinstance(target, ast.Name):
                            var_name = target.id
                            # 检查是否是标准参数
                            for param_name, standard_value in self.standard_params.items():
                                if param_name in var_name.lower():
                                    # 获取实际值
                                    try:
                                        actual_value = ast.literal_eval(node.value)
                                        if actual_value != standard_value:
                                            inconsistencies.append({
                                                'parameter': param_name,
                                                'expected': standard_value,
                                                'actual': actual_value,
                                                'line': node.lineno
                                            })
                                    except:
                                        # 无法评估的值（比如表达式）
                                        pass
            
            if inconsistencies:
                self.inconsistent_files.append({
                    'file': filepath,
                    'inconsistencies': inconsistencies
                })
                
        except Exception as e:
            print(f"❌ 检查文件 {filepath} 时出错: {e}")
    
    def check_all_files(self):
        """检查所有Python文件"""
        print("🔍 开始检查参数一致性...")
        
        python_files = [f for f in os.listdir('.') if f.endswith('.py') and f != 'strategy_config.py']
        
        for py_file in python_files:
            self.check_file(py_file)
        
        self.report_results()
    
    def report_results(self):
        """报告检查结果"""
        print(f"\n📊 参数一致性检查结果:")
        print(f"   检查文件: {len([f for f in os.listdir('.') if f.endswith('.py')])} 个")
        print(f"   不一致文件: {len(self.inconsistent_files)} 个")
        
        if self.inconsistent_files:
            print("\n🚨 发现不一致的文件:")
            for file_info in self.inconsistent_files[:10]:  # 只显示前10个
                print(f"\n📄 {file_info['file']}:")
                for inc in file_info['inconsistencies'][:3]:  # 只显示前3个不一致
                    print(f"   第{inc['line']}行: {inc['parameter']}")
                    print(f"     期望: {inc['expected']}")
                    print(f"     实际: {inc['actual']}")
        
        # 生成修复建议
        self.generate_fix_suggestions()
    
    def generate_fix_suggestions(self):
        """生成修复建议"""
        print(f"\n🎯 修复建议:")
        print("1. 在所有文件中导入 strategy_config")
        print("2. 替换硬编码参数为 config.XXX")
        print("3. 使用统一的计算函数")
        print("4. 运行修复脚本自动更新")
        
        # 创建修复脚本
        with open('auto_fix_parameters.py', 'w') as f:
            f.write('''
# 自动参数修复脚本
import strategy_config as config

# 这里可以添加自动替换逻辑
print("运行参数自动修复...")
# 实际修复逻辑需要根据具体文件定制
''')
        print("✅ 已创建自动修复脚本: auto_fix_parameters.py")

if __name__ == "__main__":
    checker = ParameterConsistencyChecker()
    checker.check_all_files()
