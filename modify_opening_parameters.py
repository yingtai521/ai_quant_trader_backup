#!/usr/bin/env python3
"""
直接修改开仓参数
"""

def modify_opening_parameters():
    filename = "fixed_multi_coin_strategy.py"
    
    print("🔧 开始修改开仓参数...")
    
    # 读取文件内容
    with open(filename, 'r') as f:
        content = f.read()
    
    # 定义要修改的参数映射
    parameter_changes = {
        # 原值 -> 新值
        'volatility_threshold = 0.003': 'volatility_threshold = 0.0008',  # 0.3% -> 0.08%
        'volatility_threshold=0.003': 'volatility_threshold=0.0008',
        'self.volatility_threshold = 0.003': 'self.volatility_threshold = 0.0008',
        
        'bb_width_threshold = 0.02': 'bb_width_threshold = 0.006',  # 2.0% -> 0.6%
        'bb_width_threshold=0.02': 'bb_width_threshold=0.006',
        'self.bb_width_threshold = 0.02': 'self.bb_width_threshold = 0.006',
        
        'min_confidence = 0.7': 'min_confidence = 0.55',  # 70% -> 55%
        'min_confidence=0.7': 'min_confidence=0.55',
        'self.min_confidence = 0.7': 'self.min_confidence = 0.55',
        'confidence_threshold = 0.7': 'confidence_threshold = 0.55'
    }
    
    # 应用修改
    modified_count = 0
    for old_value, new_value in parameter_changes.items():
        if old_value in content:
            content = content.replace(old_value, new_value)
            print(f"  ✅ 修改: {old_value} → {new_value}")
            modified_count += 1
    
    if modified_count > 0:
        # 备份原文件
        import shutil
        shutil.copy2(filename, f"{filename}.backup")
        print(f"  📁 已创建备份: {filename}.backup")
        
        # 写入修改后的内容
        with open(filename, 'w') as f:
            f.write(content)
        
        print(f"🎯 成功修改了 {modified_count} 个开仓参数")
        print("🔄 参数调整总结:")
        print("   • 波动率阈值: 0.3% → 0.08% (降低73%)")
        print("   • 布林带宽度: 2.0% → 0.6% (降低70%)")
        print("   • 置信度阈值: 70% → 55% (降低21%)")
    else:
        print("❌ 未找到需要修改的参数，可能需要手动查找")
        
        # 尝试查找类似的参数模式
        print("\n🔍 尝试查找类似参数...")
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if any(keyword in line.lower() for keyword in ['volatility', 'bb_width', 'confidence', 'threshold']):
                print(f"  第{i+1}行: {line.strip()}")

if __name__ == "__main__":
    modify_opening_parameters()
