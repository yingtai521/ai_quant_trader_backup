import json
import os
from datetime import datetime

class SmartDecisionMaker:
    """基于项目分析的智能决策"""
    
    def __init__(self):
        self.analysis_file = 'project_analysis_report.json'
        self.decision_result = {
            'timestamp': datetime.now().isoformat(),
            'recommended_actions': [],
            'priority_level': 'medium',
            'estimated_time': '未知',
            'risks_identified': []
        }
    
    def load_analysis(self):
        """加载分析结果"""
        if not os.path.exists(self.analysis_file):
            print("❌ 未找到项目分析报告，请先运行项目分析器")
            return None
        
        with open(self.analysis_file, 'r') as f:
            return json.load(f)
    
    def analyze_strategy_files(self, analysis):
        """分析策略文件状态"""
        strategy_files = analysis.get('strategy_files', {})
        
        if not strategy_files:
            self.decision_result['recommended_actions'].append({
                'action': '创建基础策略文件',
                'reason': '未找到策略相关文件',
                'priority': 'high',
                'estimated_time': '1-2小时'
            })
            return
        
        # 检查主策略文件
        main_strategy = None
        for file_path in strategy_files:
            if 'fixed_multi_coin_strategy' in file_path:
                main_strategy = file_path
                break
        
        if main_strategy:
            file_info = strategy_files[main_strategy]
            self.decision_result['recommended_actions'].append({
                'action': f'验证主策略文件: {main_strategy}',
                'reason': f'找到策略文件，包含 {len(file_info.get("parameters", {}))} 个参数',
                'priority': 'high',
                'estimated_time': '30分钟'
            })
        else:
            self.decision_result['recommended_actions'].append({
                'action': '定位或创建主策略文件',
                'reason': '未找到 fixed_multi_coin_strategy.py',
                'priority': 'high',
                'estimated_time': '1小时'
            })
    
    def analyze_parameters(self, analysis):
        """分析参数配置"""
        all_params = {}
        for file_info in analysis.get('python_files', {}).values():
            for param, value in file_info.get('parameters', {}).items():
                all_params[param] = value
        
        # 检查关键参数
        critical_params = {
            'initial_capital': '初始资金',
            'leverage': '杠杆倍数', 
            'volatility_threshold': '波动率阈值',
            'confidence_threshold': '置信度阈值'
        }
        
        missing_params = []
        for param, desc in critical_params.items():
            found = False
            for existing_param in all_params:
                if param in existing_param.lower():
                    found = True
                    break
            if not found:
                missing_params.append(desc)
        
        if missing_params:
            self.decision_result['recommended_actions'].append({
                'action': '配置缺失的关键参数',
                'reason': f'缺失参数: {", ".join(missing_params)}',
                'priority': 'high',
                'estimated_time': '30分钟'
            })
    
    def analyze_issues(self, analysis):
        """分析检测到的问题"""
        issues = analysis.get('issues_detected', [])
        
        if issues:
            self.decision_result['priority_level'] = 'high'
            self.decision_result['risks_identified'].extend(issues)
            
            for issue in issues[:3]:  # 只处理前3个最严重的问题
                self.decision_result['recommended_actions'].append({
                    'action': f'修复问题: {issue}',
                    'reason': '检测到项目问题',
                    'priority': 'high',
                    'estimated_time': '30分钟-1小时'
                })
    
    def recommend_next_steps(self):
        """推荐下一步行动"""
        analysis = self.load_analysis()
        if not analysis:
            return
        
        print("\n🤖 基于项目分析的智能决策")
        print("="*60)
        
        self.analyze_strategy_files(analysis)
        self.analyze_parameters(analysis) 
        self.analyze_issues(analysis)
        
        # 如果没有发现问题，推荐正常流程
        if not self.decision_result['recommended_actions']:
            self.decision_result['recommended_actions'].append({
                'action': '运行全面策略回测',
                'reason': '项目结构完整，可以开始验证',
                'priority': 'medium',
                'estimated_time': '2-3小时'
            })
        
        # 打印推荐行动
        print(f"📊 项目状态: {len(analysis.get('python_files', {}))} 个Python文件")
        print(f"🎯 优先级: {self.decision_result['priority_level']}")
        
        print(f"\n📋 推荐行动 ({len(self.decision_result['recommended_actions'])} 个):")
        for i, action in enumerate(self.decision_result['recommended_actions'], 1):
            print(f"{i}. [{action['priority'].upper()}] {action['action']}")
            print(f"   原因: {action['reason']}")
            print(f"   预计时间: {action['estimated_time']}")
        
        if self.decision_result['risks_identified']:
            print(f"\n🚨 识别到风险 ({len(self.decision_result['risks_identified'])} 个):")
            for risk in self.decision_result['risks_identified']:
                print(f"   • {risk}")
        
        print(f"\n💡 建议执行顺序:")
        print("   1. 修复高优先级问题")
        print("   2. 验证策略文件完整性") 
        print("   3. 运行回测验证")
        print("   4. 准备服务器部署")
        
        # 保存决策结果
        with open('smart_decision_report.json', 'w') as f:
            json.dump(self.decision_result, f, indent=2, default=str)
        
        print(f"\n💾 决策报告已保存: smart_decision_report.json")

if __name__ == "__main__":
    decision_maker = SmartDecisionMaker()
    decision_maker.recommend_next_steps()
