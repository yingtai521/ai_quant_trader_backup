import os
import glob
import json
import pandas as pd
from datetime import datetime

class ProjectAnalyzer:
    """分析整个量化交易项目结构"""
    
    def __init__(self):
        self.project_root = os.getcwd()
        self.analysis_result = {
            'timestamp': datetime.now().isoformat(),
            'project_structure': {},
            'python_files': {},
            'strategy_files': {},
            'parameters_found': {},
            'issues_detected': []
        }
    
    def analyze_project_structure(self):
        """分析项目目录结构"""
        print("🔍 扫描项目目录结构...")
        
        for root, dirs, files in os.walk(self.project_root):
            # 过滤掉虚拟环境等目录
            if 'venv' in root or '.git' in root or '__pycache__' in root:
                continue
                
            relative_path = os.path.relpath(root, self.project_root)
            if relative_path == '.':
                relative_path = '/'
                
            self.analysis_result['project_structure'][relative_path] = {
                'files': [f for f in files if not f.startswith('.')],
                'dirs': [d for d in dirs if not d.startswith('.')]
            }
    
    def analyze_python_files(self):
        """分析Python文件内容"""
        print("📄 分析Python文件...")
        
        python_files = glob.glob("**/*.py", recursive=True)
        
        for py_file in python_files:
            # 跳过虚拟环境中的文件
            if 'venv' in py_file or '__pycache__' in py_file:
                continue
                
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                file_info = {
                    'size': os.path.getsize(py_file),
                    'lines': len(content.splitlines()),
                    'imports': self.extract_imports(content),
                    'classes': self.extract_classes(content),
                    'functions': self.extract_functions(content),
                    'parameters': self.extract_parameters(content),
                    'strategy_related': self.is_strategy_related(content)
                }
                
                self.analysis_result['python_files'][py_file] = file_info
                
                # 特别关注策略文件
                if file_info['strategy_related']:
                    self.analysis_result['strategy_files'][py_file] = file_info
                    
            except Exception as e:
                print(f"❌ 分析文件 {py_file} 时出错: {e}")
    
    def extract_imports(self, content):
        """提取导入语句"""
        imports = []
        lines = content.splitlines()
        for line in lines:
            line = line.strip()
            if line.startswith(('import ', 'from ')):
                imports.append(line)
        return imports
    
    def extract_classes(self, content):
        """提取类定义"""
        classes = []
        lines = content.splitlines()
        for line in lines:
            line = line.strip()
            if line.startswith('class '):
                classes.append(line)
        return classes
    
    def extract_functions(self, content):
        """提取函数定义"""
        functions = []
        lines = content.splitlines()
        for line in lines:
            line = line.strip()
            if line.startswith('def ') and not line.startswith('def __'):
                functions.append(line)
        return functions
    
    def extract_parameters(self, content):
        """提取策略参数"""
        parameters = {}
        
        # 查找常见的参数模式
        lines = content.splitlines()
        for i, line in enumerate(lines):
            line = line.strip()
            
            # 查找赋值语句中的参数
            if '=' in line and not line.startswith('#'):
                parts = line.split('=')
                if len(parts) == 2:
                    key = parts[0].strip()
                    value = parts[1].strip().rstrip(',')
                    
                    # 过滤出可能的策略参数
                    param_keywords = [
                        'threshold', 'ratio', 'leverage', 'capital', 'volatility',
                        'confidence', 'stop', 'loss', 'profit', 'position', 'add'
                    ]
                    
                    if any(keyword in key.lower() for keyword in param_keywords):
                        try:
                            # 尝试评估值
                            parameters[key] = eval(value)
                        except:
                            parameters[key] = value
            
            # 查找字典中的参数
            if 'self.' in line and '=' in line:
                parts = line.split('=')
                if len(parts) == 2:
                    key = parts[0].strip()
                    value = parts[1].strip().rstrip(',')
                    if 'self.' in key:
                        param_name = key.replace('self.', '')
                        try:
                            parameters[param_name] = eval(value)
                        except:
                            parameters[param_name] = value
        
        return parameters
    
    def is_strategy_related(self, content):
        """判断是否为策略相关文件"""
        strategy_keywords = [
            'binance', 'trade', 'strategy', 'position', 'leverage',
            'stop_loss', 'take_profit', 'volatility', 'sma', 'rsi',
            'bollinger', 'confidence', 'backtest'
        ]
        
        content_lower = content.lower()
        return any(keyword in content_lower for keyword in strategy_keywords)
    
    def analyze_config_files(self):
        """分析配置文件"""
        print("⚙️  扫描配置文件...")
        
        config_files = [
            '.env', 'requirements.txt', 'config.json', 'settings.py',
            'config.py', '*.yaml', '*.yml'
        ]
        
        for pattern in config_files:
            files = glob.glob(pattern)
            for config_file in files:
                try:
                    with open(config_file, 'r') as f:
                        content = f.read()
                    self.analysis_result['parameters_found'][config_file] = content
                except Exception as e:
                    print(f"❌ 读取配置文件 {config_file} 失败: {e}")
    
    def detect_issues(self):
        """检测潜在问题"""
        print("🚨 检测潜在问题...")
        
        # 检查缺少的关键文件
        critical_files = [
            'fixed_multi_coin_strategy.py',
            '.env',
            'requirements.txt'
        ]
        
        for file in critical_files:
            if not os.path.exists(file):
                self.analysis_result['issues_detected'].append(f"缺少关键文件: {file}")
        
        # 检查Python文件中的语法问题
        for py_file, info in self.analysis_result['python_files'].items():
            if info['lines'] == 0:
                self.analysis_result['issues_detected'].append(f"空文件: {py_file}")
        
        # 检查参数一致性
        self.check_parameter_consistency()
    
    def check_parameter_consistency(self):
        """检查参数一致性"""
        all_params = {}
        for py_file, info in self.analysis_result['python_files'].items():
            for param, value in info['parameters'].items():
                if param in all_params and all_params[param] != value:
                    self.analysis_result['issues_detected'].append(
                        f"参数不一致: {param} 在 {py_file} 中为 {value}, 之前为 {all_params[param]}"
                    )
                all_params[param] = value
    
    def generate_report(self):
        """生成分析报告"""
        print("\n" + "="*80)
        print("📊 量化交易项目分析报告")
        print("="*80)
        
        print(f"📅 分析时间: {self.analysis_result['timestamp']}")
        print(f"📁 项目根目录: {self.project_root}")
        
        print(f"\n📋 项目结构:")
        for path, info in self.analysis_result['project_structure'].items():
            if info['files'] or info['dirs']:
                print(f"  {path}/")
                for file in info['files'][:10]:  # 只显示前10个文件
                    print(f"    📄 {file}")
                if len(info['files']) > 10:
                    print(f"    ... 还有 {len(info['files']) - 10} 个文件")
        
        print(f"\n🐍 Python文件分析 ({len(self.analysis_result['python_files'])} 个文件):")
        for py_file, info in self.analysis_result['python_files'].items():
            print(f"  📄 {py_file}")
            print(f"    行数: {info['lines']}, 大小: {info['size']} 字节")
            if info['classes']:
                print(f"    类: {', '.join(info['classes'])}")
            if info['parameters']:
                print(f"    参数: {len(info['parameters'])} 个")
        
        print(f"\n🎯 策略相关文件 ({len(self.analysis_result['strategy_files'])} 个):")
        for strategy_file in self.analysis_result['strategy_files']:
            print(f"  ✅ {strategy_file}")
        
        print(f"\n⚙️  找到的参数:")
        param_summary = {}
        for py_file, info in self.analysis_result['python_files'].items():
            for param, value in info['parameters'].items():
                if param not in ['i', 'j', 'k', 'x', 'y', 'z']:  # 过滤掉简单变量
                    param_summary[param] = value
                    print(f"  {param} = {value}")
        
        print(f"\n🚨 检测到的问题 ({len(self.analysis_result['issues_detected'])} 个):")
        for issue in self.analysis_result['issues_detected']:
            print(f"  ❌ {issue}")
        
        if not self.analysis_result['issues_detected']:
            print("  ✅ 未发现重大问题")
        
        # 保存详细报告
        with open('project_analysis_report.json', 'w') as f:
            json.dump(self.analysis_result, f, indent=2, default=str)
        
        print(f"\n💾 详细报告已保存至: project_analysis_report.json")
        print("="*80)
    
    def run_analysis(self):
        """运行完整分析"""
        print("🚀 开始分析量化交易项目...")
        self.analyze_project_structure()
        self.analyze_python_files()
        self.analyze_config_files()
        self.detect_issues()
        self.generate_report()
        
        return self.analysis_result

if __name__ == "__main__":
    analyzer = ProjectAnalyzer()
    results = analyzer.run_analysis()
    
    print("\n🎯 基于分析结果的建议:")
    
    # 基于分析给出建议
    if 'fixed_multi_coin_strategy.py' in analyzer.analysis_result['python_files']:
        print("✅ 找到主策略文件: fixed_multi_coin_strategy.py")
        strategy_info = analyzer.analysis_result['python_files']['fixed_multi_coin_strategy.py']
        print(f"   参数数量: {len(strategy_info['parameters'])}")
        print(f"   函数数量: {len(strategy_info['functions'])}")
    
    if analyzer.analysis_result['issues_detected']:
        print("\n🔧 需要立即处理的问题:")
        for issue in analyzer.analysis_result['issues_detected']:
            print(f"   • {issue}")
    
    print("\n📚 下一步行动建议:")
    print("   1. 检查上述参数是否正确")
    print("   2. 修复检测到的问题")
    print("   3. 确认策略文件完整性")
    print("   4. 开始回测验证")
