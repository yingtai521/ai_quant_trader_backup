#!/usr/bin/env python3
"""
手动修复策略文件 - 直接修改关键参数
"""

def manual_fix():
    filename = "fixed_multi_coin_strategy.py"
    
    print("🔧 开始手动修复策略文件...")
    
    # 读取文件
    with open(filename, 'r') as f:
        lines = f.readlines()
    
    # 备份
    import shutil
    shutil.copy2(filename, f"{filename}.backup_manual")
    print("📁 创建手动修复备份")
    
    # 关键修改
    modifications = 0
    
    for i in range(len(lines)):
        line = lines[i]
        
        # 修改波动率阈值 - 第130行附近
        if 'volatility < 0.5' in line and '#' in line:
            lines[i] = line.replace('volatility < 0.5', 'volatility < 0.02')
            print(f"✅ 修改第{i+1}行: 波动率阈值 0.5% → 0.02%")
            modifications += 1
        
        # 修改置信度阈值 - 第296行附近  
        elif 'confidence > 0.55' in line:
            lines[i] = line.replace('confidence > 0.55', 'confidence > 0.40')
            print(f"✅ 修改第{i+1}行: 置信度阈值 0.55 → 0.40")
            modifications += 1
        
        # 修改信号生成中的波动率要求
        elif 'volatility > 0.2' in line and '#' not in line:
            lines[i] = line.replace('volatility > 0.2', 'volatility > 0.01')
            print(f"✅ 修改第{i+1}行: 信号波动率要求 0.2% → 0.01%")
            modifications += 1
        
        elif 'volatility > 0.3' in line and '#' not in line:
            lines[i] = line.replace('volatility > 0.3', 'volatility > 0.015')  
            print(f"✅ 修改第{i+1}行: 信号波动率要求 0.3% → 0.015%")
            modifications += 1
    
    # 写入修改后的内容
    if modifications > 0:
        with open(filename, 'w') as f:
            f.writelines(lines)
        
        print(f"\n🎯 手动修复完成: {modifications} 处修改")
        print("📊 修改总结:")
        print("   • 窄幅震荡波动率阈值: 0.5% → 0.02%")
        print("   • 交易置信度阈值: 0.55 → 0.40")
        print("   • 信号生成波动率要求: 0.2%/0.3% → 0.01%/0.015%")
    else:
        print("❌ 未找到需要修改的参数")

if __name__ == "__main__":
    manual_fix()
