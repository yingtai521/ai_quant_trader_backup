
"""
修复版进度跟踪器
"""

import glob
import json
import os
import numpy as np

class FixedProgressTracker:
    def __init__(self):
        self.phase_requirements = {
            'phase1': {
                'name': '纯数据收集',
                'duration': '7天',
                'data_points_required': 2016,
                'completion_criteria': '数据量达标 + 数据质量合格',
            },
            'phase2': {
                'name': '观察分析', 
                'duration': '14天',
                'data_points_required': 4032,
                'completion_criteria': '策略信号稳定性验证',
            },
            'phase3': {
                'name': '谨慎评估',
                'duration': '30天', 
                'data_points_required': 8640,
                'completion_criteria': '统计显著性验证',
            }
        }
        
        self.current_progress = {
            'phase1': {'data_points': 0, 'completed': False},
            'phase2': {'data_points': 0, 'completed': False},
            'phase3': {'data_points': 0, 'completed': False}
        }
    
    def load_existing_data(self):
        """加载现有数据进度"""
        data_files = glob.glob("market_data_*.json") + glob.glob("real_market_data_*.json")
        
        total_data_points = 0
        for file in data_files:
            try:
                with open(file, 'r') as f:
                    data = json.load(f)
                    if 'metadata' in data and 'total_data_points' in data['metadata']:
                        total_data_points += data['metadata']['total_data_points']
                    elif 'collected_data' in data:
                        total_data_points += len(data['collected_data'])
            except:
                continue
        
        self.current_progress['phase1']['data_points'] = total_data_points
        
        # 评估阶段完成状态
        if total_data_points >= self.phase_requirements['phase1']['data_points_required']:
            self.current_progress['phase1']['completed'] = True
    
    def display_progress(self):
        """显示进度仪表盘"""
        self.load_existing_data()
        
        print("📈 数据积累进度")
        print("=" * 50)
        
        for phase, requirements in self.phase_requirements.items():
            progress = self.current_progress[phase]
            
            # 计算进度百分比
            progress_pct = min(100, (progress['data_points'] / requirements['data_points_required']) * 100)
            
            # 进度条
            bars = int(progress_pct / 5)
            progress_bar = "[" + "█" * bars + " " * (20 - bars) + "]"
            
            print(f"{requirements['name']} ({requirements['duration']})")
            print(f"进度: {progress_bar} {progress_pct:.1f}%")
            print(f"数据点: {progress['data_points']}/{requirements['data_points_required']}")
            
            if progress['completed']:
                print("✅ 阶段完成")
            else:
                print("🔄 进行中")
            print("-" * 40)

# 运行修复版跟踪器
tracker = FixedProgressTracker()
tracker.display_progress()

print("\n💡 当前状态: 需要大量真实交易所数据进行回测")
print("🎯 下一步: 立即开始获取真实数据")
