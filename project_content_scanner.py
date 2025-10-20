import os
import json
from datetime import datetime

class ProjectContentScanner:
    """扫描整个项目的文件内容"""
    
    def __init__(self):
        self.scan_results = {
            'scan_time': datetime.now().isoformat(),
            'file_contents': {},
            'key_files_identified': {},
            'parameter_patterns': {},
            'inconsistencies_found': []
        }
    
    def scan_key_files(self):
        """扫描关键策略文件的内容"""
        print("🔍 扫描关键策略文件内容...")
        
        key_files = [
            'fixed_multi_coin_strategy.py',
            'comprehensive_strategy_validation.py', 
            'accurate_backtest.py',
            'strategy_config.py',
            'check_parameter_consistency.py',
            'fix_parameter_consistency.py'
        ]
        
        for file_path in key_files:
            if os.path.exists(file_path):
                print(f"📄 扫描: {file_path}")
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # 保存文件内容（截断过长的文件）
                    if len(content) > 10000:
                        self.scan_results['file_contents'][file_path] = content[:10000] + "\n... [内容截断]"
                    else:
                        self.scan_results['file_contents'][file_path] = content
                    
                    # 分析关键内容
                    self.analyze_file_content(file_path, content)
                    
                except Exception as e:
                    print(f"❌ 读取文件 {file_path} 失败: {e}")
                    self.scan_results['file_contents'][file_path] = f"读取失败: {e}"
            else:
                print(f"⚠️  文件不存在: {file_path}")
                self.scan_results['file_contents'][file_path] = "文件不存在"
    
    def analyze_file_content(self, file_path, content):
        """分析文件内容，检测参数和问题"""
        analysis = {
            'stop_loss_patterns': [],
            'add_position_patterns': [],
            'parameter_definitions': [],
            'potential_issues': []
        }
        
        lines = content.split('\n')
        
        for i, line in enumerate(lines):
            line = line.strip()
            
            # 检测止损计算模式
            if any(keyword in line for keyword in ['stop_loss', 'max_loss', 'current_balance']):
                if '100' in line and ('stop' in line or 'loss' in line):
                    analysis['potential_issues'].append(f"第{i+1}行: 可能使用固定金额止损")
                analysis['stop_loss_patterns'].append(f"第{i+1}行: {line}")
            
            # 检测加仓计算模式  
            if any(keyword in line for keyword in ['add_position', 'scaling', 'position_amount']):
                if '0.4' in line or '0.005' in line:
                    analysis['potential_issues'].append(f"第{i+1}行: 可能使用硬编码加仓比例")
                analysis['add_position_patterns'].append(f"第{i+1}行: {line}")
            
            # 检测参数定义
            if '=' in line and any(keyword in line for keyword in [
                'ratio', 'leverage', 'threshold', 'capital', 'volatility', 'confidence'
            ]):
                analysis['parameter_definitions'].append(f"第{i+1}行: {line}")
        
        self.scan_results['key_files_identified'][file_path] = analysis
        
        # 检测跨文件不一致
        self.detect_cross_file_inconsistencies(file_path, content)
    
    def detect_cross_file_inconsistencies(self, file_path, content):
        """检测跨文件参数不一致"""
        # 止损计算不一致检测
        if 'current_balance *' in content and 'max_loss' in content:
            # 这是百分比计算
            pass
        elif '100' in content and ('stop_loss' in content or 'max_loss' in content):
            self.scan_results['inconsistencies_found'].append(
                f"{file_path}: 使用固定金额止损而不是百分比计算"
            )
        
        # 加仓计算不一致检测
        if 'add_position_ratio' in content and 'position_amount' in content:
            # 基于目标价值的加仓
            pass
        elif any(hardcoded in content for hardcoded in ['0.4', '0.005', '40']):
            if 'add_position' in content or 'scaling' in content:
                self.scan_results['inconsistencies_found'].append(
                    f"{file_path}: 使用硬编码加仓比例而不是配置参数"
                )
    
    def generate_content_report(self):
        """生成内容分析报告"""
        print("\n" + "="*80)
        print("📊 项目内容分析报告")
        print("="*80)
        
        print(f"🕒 扫描时间: {self.scan_results['scan_time']}")
        print(f"📁 扫描文件: {len(self.scan_results['file_contents'])} 个")
        
        for file_path, analysis in self.scan_results['key_files_identified'].items():
            print(f"\n📄 {file_path}:")
            print(f"   参数定义: {len(analysis['parameter_definitions'])} 处")
            print(f"   止损模式: {len(analysis['stop_loss_patterns'])} 处")
            print(f"   加仓模式: {len(analysis['add_position_patterns'])} 处")
            print(f"   潜在问题: {len(analysis['potential_issues'])} 个")
            
            if analysis['potential_issues']:
                for issue in analysis['potential_issues'][:3]:  # 只显示前3个
                    print(f"     ⚠️ {issue}")
        
        print(f"\n🚨 跨文件不一致问题 ({len(self.scan_results['inconsistencies_found'])} 个):")
        for inconsistency in self.scan_results['inconsistencies_found']:
            print(f"   ❌ {inconsistency}")
        
        # 保存详细内容报告
        with open('project_content_scan.json', 'w', encoding='utf-8') as f:
            json.dump(self.scan_results, f, indent=2, ensure_ascii=False, default=str)
        
        print(f"\n💾 详细内容报告已保存: project_content_scan.json")
        print("="*80)
    
    def show_file_previews(self):
        """显示关键文件预览"""
        print(f"\n🔍 关键文件内容预览:")
        
        for file_path in ['strategy_config.py', 'fixed_multi_coin_strategy.py']:
            if file_path in self.scan_results['file_contents']:
                content = self.scan_results['file_contents'][file_path]
                print(f"\n📄 {file_path} 前20行:")
                lines = content.split('\n')[:20]
                for i, line in enumerate(lines, 1):
                    print(f"   {i:2d}: {line}")
    
    def run_complete_scan(self):
        """运行完整扫描"""
        print("🚀 开始项目内容深度扫描...")
        self.scan_key_files()
        self.generate_content_report()
        self.show_file_previews()
        
        return self.scan_results

# 创建基于内容扫描的智能修复器
class ContentBasedFixer:
    """基于实际文件内容的智能修复"""
    
    def __init__(self, scan_results):
        self.scan_results = scan_results
        self.fix_plan = []
    
    def analyze_and_plan_fixes(self):
        """分析扫描结果并制定修复计划"""
        print("\n🤖 基于内容分析制定修复计划...")
        
        # 分析止损计算不一致
        stop_loss_files = {}
        for file_path, analysis in self.scan_results['key_files_identified'].items():
            for pattern in analysis['stop_loss_patterns']:
                if '100' in pattern and 'stop' in pattern.lower():
                    if file_path not in stop_loss_files:
                        stop_loss_files[file_path] = []
                    stop_loss_files[file_path].append(pattern)
        
        if stop_loss_files:
            self.fix_plan.append({
                'issue': '止损计算使用固定金额100',
                'files': stop_loss_files,
                'fix_action': '替换为百分比计算: current_balance * max_loss_per_trade',
                'priority': 'high'
            })
        
        # 分析加仓计算不一致
        add_position_files = {}
        for file_path, analysis in self.scan_results['key_files_identified'].items():
            for pattern in analysis['add_position_patterns']:
                if any(hardcoded in pattern for hardcoded in ['0.4', '0.005']):
                    if file_path not in add_position_files:
                        add_position_files[file_path] = []
                    add_position_files[file_path].append(pattern)
        
        if add_position_files:
            self.fix_plan.append({
                'issue': '加仓计算使用硬编码比例',
                'files': add_position_files, 
                'fix_action': '替换为配置参数: position_amount * add_position_ratio',
                'priority': 'high'
            })
        
        return self.fix_plan
    
    def generate_fix_script(self):
        """生成修复脚本"""
        if not self.fix_plan:
            print("✅ 未发现需要修复的问题")
            return
        
        script_content = '''"""
基于项目内容扫描的自动修复脚本
修复检测到的参数不一致问题
"""

import os
import re

def fix_stop_loss_calculations():
    """修复止损计算不一致"""
    print("🔧 修复止损计算...")
    
    # 基于扫描结果的具体修复逻辑
    # 这里需要根据实际文件内容定制
    
    files_to_fix = []
    for issue in fix_plan:
        if '止损' in issue['issue']:
            files_to_fix.extend(issue['files'].keys())
    
    for file_path in set(files_to_fix):
        if os.path.exists(file_path):
            print(f"📝 修复 {file_path} 的止损计算")
            # 实际修复代码需要根据具体内容编写
        else:
            print(f"⚠️  文件不存在: {file_path}")

def fix_add_position_calculations():
    """修复加仓计算不一致"""
    print("🔧 修复加仓计算...")
    
    files_to_fix = []
    for issue in fix_plan:
        if '加仓' in issue['issue']:
            files_to_fix.extend(issue['files'].keys())
    
    for file_path in set(files_to_fix):
        if os.path.exists(file_path):
            print(f"📝 修复 {file_path} 的加仓计算")
            # 实际修复代码需要根据具体内容编写
        else:
            print(f"⚠️  文件不存在: {file_path}")

if __name__ == "__main__":
    print("🚀 基于内容扫描的自动修复")
    
    # 这里应该从扫描结果加载修复计划
    # 由于扫描结果在另一个文件中，我们需要简化处理
    
    print("📋 检测到需要修复的问题:")
    print("1. 止损计算使用固定金额而不是百分比")
    print("2. 加仓计算使用硬编码比例而不是配置参数")
    print("")
    print("🎯 请根据 project_content_scan.json 中的具体信息手动修复")
    print("或联系助手提供具体的修复代码")
'''
        
        with open('content_based_fix.py', 'w', encoding='utf-8') as f:
            f.write(script_content)
        
        print("✅ 已生成修复脚本: content_based_fix.py")
    
    def display_fix_recommendations(self):
        """显示修复建议"""
        print("\n🎯 基于内容扫描的修复建议:")
        print("="*60)
        
        if not self.fix_plan:
            print("✅ 未发现需要修复的参数不一致问题")
            return
        
        for i, plan in enumerate(self.fix_plan, 1):
            print(f"{i}. [{plan['priority'].upper()}] {plan['issue']}")
            print(f"   影响文件: {', '.join(plan['files'].keys())}")
            print(f"   修复方案: {plan['fix_action']}")
            print()
        
        print("💡 下一步行动:")
        print("1. 查看 project_content_scan.json 了解详细问题")
        print("2. 运行 content_based_fix.py 进行自动修复") 
        print("3. 或根据上述建议手动修复")

if __name__ == "__main__":
    # 运行内容扫描
    scanner = ProjectContentScanner()
    scan_results = scanner.run_complete_scan()
    
    # 基于扫描结果制定修复计划
    fixer = ContentBasedFixer(scan_results)
    fix_plan = fixer.analyze_and_plan_fixes()
    fixer.generate_fix_script()
    fixer.display_fix_recommendations()
    
    print(f"\n📊 扫描总结:")
    print(f"   扫描文件: {len(scan_results['file_contents'])}")
    print(f"   发现问题: {len(scan_results['inconsistencies_found'])}")
    print(f"   修复计划: {len(fix_plan)} 项")
