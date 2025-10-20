"""
针对性修复脚本 - 根据具体问题修复
"""

import os

def fix_specific_issues():
    """修复具体发现的问题"""
    
    # 修复 accurate_backtest.py - 确保有 add_position_ratio 定义
    if os.path.exists('accurate_backtest.py'):
        print("🔧 修复 accurate_backtest.py 的 add_position_ratio...")
        with open('accurate_backtest.py', 'r') as f:
            content = f.read()
        
        # 检查是否在 __init__ 中定义了 add_position_ratio
        if 'self.add_position_ratio' not in content:
            # 在合适的位置添加
            if 'self.first_position_ratio' in content:
                content = content.replace(
                    'self.first_position_ratio = config.FIRST_POSITION_RATIO',
                    'self.first_position_ratio = config.FIRST_POSITION_RATIO\n        self.add_position_ratio = config.ADD_POSITION_RATIO'
                )
                print("✅ 添加 add_position_ratio 定义")
        
        # 检查加仓计算是否使用配置
        if "position['size'] * 0.4" in content:
            content = content.replace(
                "position['size'] * 0.4", 
                "position['size'] * self.add_position_ratio"
            )
            print("✅ 修复加仓计算使用配置")
        
        with open('accurate_backtest.py', 'w') as f:
            f.write(content)
    
    # 修复 comprehensive_strategy_validation.py 的残留硬编码
    if os.path.exists('comprehensive_strategy_validation.py'):
        print("🔧 修复 comprehensive_strategy_validation.py 残留硬编码...")
        with open('comprehensive_strategy_validation.py', 'r') as f:
            content = f.read()
        
        # 修复所有剩余的 0.4 硬编码（不在注释中的）
        lines = content.split('\n')
        new_lines = []
        for line in lines:
            if '0.4' in line and not line.strip().startswith('#') and 'config' not in line:
                if 'add_position_ratio' in line:
                    new_line = line.replace('0.4', 'config.ADD_POSITION_RATIO')
                    print(f"✅ 修复行: {line.strip()} -> {new_line.strip()}")
                    new_lines.append(new_line)
                else:
                    new_lines.append(line)
            elif '100' in line and not line.strip().startswith('#') and 'config' not in line and 'leverage' in line:
                new_line = line.replace('100', 'config.LEVERAGE')
                print(f"✅ 修复行: {line.strip()} -> {new_line.strip()}")
                new_lines.append(new_line)
            else:
                new_lines.append(line)
        
        with open('comprehensive_strategy_validation.py', 'w') as f:
            f.write('\n'.join(new_lines))

if __name__ == "__main__":
    fix_specific_issues()
    print("🎯 针对性修复完成!")
    print("🚀 运行验证: ./smart_new_chat.sh")
