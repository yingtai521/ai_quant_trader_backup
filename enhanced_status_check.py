"""
增强版状态检查 - 显示详细修复信息
"""
import os
import json
from datetime import datetime

def get_detailed_status():
    print("🔍 详细项目状态检查")
    print("="*50)
    
    # 检查关键文件的参数使用情况
    key_files = ['accurate_backtest.py', 'comprehensive_strategy_validation.py']
    
    for file in key_files:
        if os.path.exists(file):
            print(f"\n📄 {file}:")
            with open(file, 'r') as f:
                content = f.read()
            
            # 检查关键参数模式
            checks = [
                ('固定金额止损', 'current_profit <= -100'),
                ('硬编码加仓', "position['size'] * 0.4"),
                ('配置导入', 'import unified_strategy_config'),
                ('使用配置参数', 'config.')
            ]
            
            for check_name, pattern in checks:
                if pattern in content:
                    print(f"  ✅ {check_name}: 存在")
                else:
                    print(f"  ❌ {check_name}: 缺失")
        
    # 显示配置参数
    if os.path.exists('unified_strategy_config.py'):
        print(f"\n⚙️ 统一配置参数:")
        with open('unified_strategy_config.py', 'r') as f:
            for line in f.readlines()[:10]:  # 显示前10行
                if '=' in line and not line.strip().startswith('#'):
                    print(f"  {line.strip()}")

if __name__ == "__main__":
    get_detailed_status()
