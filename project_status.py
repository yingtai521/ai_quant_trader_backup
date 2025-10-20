import os
import json

def check_project_status():
    """检查项目完整状态"""
    print("📊 AI量化交易项目状态检查")
    print("=" * 50)
    
    # 检查核心文件
    core_files = {
        'config.py': '配置系统',
        'ai_strategy_fixed.py': 'AI策略', 
        'strict_data_collector.py': '数据收集器',
        'real_ai_backtest.py': '回测系统',
        'fixed_data_loader.py': '数据加载器',
        'fixed_optimizer_complete.py': '优化器'
    }
    
    print("\\n1. 📁 核心文件状态:")
    for file, desc in core_files.items():
        if os.path.exists(file):
            size = os.path.getsize(file)
            print(f"   ✅ {file:25} - {desc:15} ({size} bytes)")
        else:
            print(f"   ❌ {file:25} - {desc:15} (缺失)")
    
    # 检查数据文件
    print("\\n2. 📊 数据文件状态:")
    data_files = [f for f in os.listdir() if f.startswith('market_data') and f.endswith('.json')]
    for file in data_files:
        size = os.path.getsize(file)
        try:
            with open(file, 'r') as f:
                data = json.load(f)
            if isinstance(data, dict) and 'collected_data' in data:
                points = len(data['collected_data'])
                status = f"✅ 标准格式 ({points} 数据点)"
            elif isinstance(data, list):
                status = f"⚠️ 列表格式 ({len(data)} 数据点)"
            else:
                status = "❌ 未知格式"
        except Exception as e:
            status = f"❌ 损坏: {e}"
        
        print(f"   📄 {file:30} - {size:6} bytes - {status}")
    
    # 检查结果文件
    print("\\n3. 📈 结果文件状态:")
    result_files = [f for f in os.listdir() if any(x in f.lower() for x in ['result', 'optimization', 'backtest'])]
    for file in result_files:
        if os.path.exists(file):
            size = os.path.getsize(file)
            print(f"   📊 {file:30} - {size:6} bytes")
    
    print("\\n🎯 项目状态检查完成!")

if __name__ == "__main__":
    check_project_status()
