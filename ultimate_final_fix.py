"""
终极修复脚本 - 彻底解决所有参数不一致问题
"""

import os
import re

def deep_fix_accurate_backtest():
    """深度修复 accurate_backtest.py"""
    print("🔧 深度修复 accurate_backtest.py...")
    
    if not os.path.exists('accurate_backtest.py'):
        print("❌ 文件不存在")
        return False
    
    with open('accurate_backtest.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 查找所有可能的加仓比例使用
    add_position_patterns = [
        # 查找 self.add_position_ratio 的赋值
        (r'self\.add_position_ratio\s*=\s*0\.4', 'self.add_position_ratio = config.ADD_POSITION_RATIO'),
        # 查找直接使用 0.4 作为加仓比例
        (r'scaling_amount\s*=\s*position\[[\'"]size[\'"]\]\s*\*\s*0\.4', 'scaling_amount = position[\'size\'] * config.ADD_POSITION_RATIO'),
        # 查找其他可能的加仓比例使用
        (r'add_position.*=.*0\.4', 'add_position = config.ADD_POSITION_RATIO'),
    ]
    
    fixed_count = 0
    for pattern, replacement in add_position_patterns:
        if re.search(pattern, content):
            content = re.sub(pattern, replacement, content)
            fixed_count += 1
            print(f"✅ 修复加仓比例: {pattern}")
    
    # 检查是否在 __init__ 中定义了 add_position_ratio
    if 'self.add_position_ratio' not in content and 'def __init__' in content:
        # 在 __init__ 方法中添加定义
        init_pattern = r'(def __init__\(self, strategy_file\):.*?)(?=def|\Z)'
        match = re.search(init_pattern, content, re.DOTALL)
        if match:
            init_block = match.group(1)
            # 在初始化块中添加配置
            new_init = init_block.replace(
                'self.first_position_ratio = 0.005',
                'self.first_position_ratio = config.FIRST_POSITION_RATIO\n        self.add_position_ratio = config.ADD_POSITION_RATIO'
            )
            content = content.replace(init_block, new_init)
            fixed_count += 1
            print("✅ 在 __init__ 中添加 add_position_ratio 定义")
    
    # 保存修复后的文件
    with open('accurate_backtest.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"✅ 完成 {fixed_count} 处修复")
    return fixed_count > 0

def deep_fix_comprehensive_validation():
    """深度修复 comprehensive_strategy_validation.py"""
    print("🔧 深度修复 comprehensive_strategy_validation.py...")
    
    if not os.path.exists('comprehensive_strategy_validation.py'):
        print("❌ 文件不存在")
        return False
    
    with open('comprehensive_strategy_validation.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 查找所有硬编码的 0.4 和 100
    hardcoded_fixes = [
        # 加仓比例硬编码
        (r'self\.add_position_ratio\s*=\s*0\.4', 'self.add_position_ratio = config.ADD_POSITION_RATIO'),
        # 杠杆硬编码
        (r'self\.leverage\s*=\s*100', 'self.leverage = config.LEVERAGE'),
        # 其他可能的硬编码 100
        (r'=\s*100\b', '= config.LEVERAGE'),  # 谨慎使用，可能误替换
    ]
    
    fixed_count = 0
    for pattern, replacement in hardcoded_fixes:
        matches = list(re.finditer(pattern, content))
        for match in matches:
            line_start = content.rfind('\n', 0, match.start()) + 1
            line_end = content.find('\n', match.start())
            line = content[line_start:line_end].strip()
            
            # 检查这一行是否已经使用了 config
            if 'config.' not in line:
                content = content[:match.start()] + replacement + content[match.end():]
                fixed_count += 1
                print(f"✅ 修复硬编码: {pattern} -> {replacement}")
    
    # 保存修复后的文件
    with open('comprehensive_strategy_validation.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"✅ 完成 {fixed_count} 处修复")
    return fixed_count > 0

def create_comprehensive_config():
    """创建完整的配置文件"""
    print("📝 创建完整配置文件...")
    
    config_content = '''"""
🎯 统一策略参数配置 - 所有文件必须使用此配置
"""

# 资金和杠杆配置
INITIAL_CAPITAL = 10000
LEVERAGE = 100

# 仓位管理配置  
FIRST_POSITION_RATIO = 0.005          # 首仓比例 0.5%
ADD_POSITION_RATIO = 0.4              # 加仓比例 40%
ADD_POSITION_TIMES = 5                # 最大加仓次数
ADD_POSITION_INTERVALS = [0.005, 0.01, 0.015, 0.02, 0.025]  # 加仓间隔

# 风险管理配置
MAX_LOSS_PER_TRADE = 0.01             # 单笔交易最大亏损 1%
TRAILING_STOP_1 = 0.03                # 追踪止盈1触发: 3%
TRAILING_STOP_2 = 0.07                # 追踪止盈2触发: 7%

# 开仓条件配置
VOLATILITY_THRESHOLD = 0.02           # 波动率阈值 2%
CONFIDENCE_THRESHOLD = 0.40           # 置信度阈值 40%

# 横盘退出配置
CONSOLIDATION_LOW_VOL = 48            # 低波动横盘时间: 48小时
CONSOLIDATION_MEDIUM_VOL = 36         # 中波动横盘时间: 36小时  
CONSOLIDATION_HIGH_VOL = 24           # 高波动横盘时间: 24小时
VOLATILITY_THRESHOLD_LOW = 0.01       # 低波动阈值: 1%
VOLATILITY_THRESHOLD_MEDIUM = 0.03    # 中波动阈值: 3%

def get_strategy_parameters():
    """获取所有策略参数"""
    return {
        'initial_capital': INITIAL_CAPITAL,
        'leverage': LEVERAGE,
        'first_position_ratio': FIRST_POSITION_RATIO,
        'add_position_ratio': ADD_POSITION_RATIO,
        'max_loss_per_trade': MAX_LOSS_PER_TRADE,
        'volatility_threshold': VOLATILITY_THRESHOLD,
        'confidence_threshold': CONFIDENCE_THRESHOLD
    }

def validate_all_parameters():
    """验证所有参数"""
    params = get_strategy_parameters()
    print("✅ 策略参数验证:")
    for key, value in params.items():
        print(f"   {key}: {value}")
    return True
'''
    
    with open('unified_strategy_config.py', 'w', encoding='utf-8') as f:
        f.write(config_content)
    
    print("✅ 完整配置文件已创建")

def verify_complete_fix():
    """验证完整修复"""
    print("🔍 验证完整修复效果...")
    
    files_to_check = ['accurate_backtest.py', 'comprehensive_strategy_validation.py']
    all_good = True
    
    for file_path in files_to_check:
        if not os.path.exists(file_path):
            print(f"❌ 文件不存在: {file_path}")
            continue
            
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        print(f"\n📄 {file_path} 验证:")
        
        # 检查配置导入
        if 'import unified_strategy_config' in content:
            print("✅ 配置导入: 存在")
        else:
            print("❌ 配置导入: 缺失")
            all_good = False
        
        # 检查配置使用次数
        config_uses = content.count('config.')
        print(f"✅ 配置使用次数: {config_uses}")
        
        # 检查关键参数使用
        key_params = {
            'accurate_backtest.py': ['INITIAL_CAPITAL', 'FIRST_POSITION_RATIO', 'ADD_POSITION_RATIO'],
            'comprehensive_strategy_validation.py': ['INITIAL_CAPITAL', 'LEVERAGE', 'FIRST_POSITION_RATIO', 'MAX_LOSS_PER_TRADE', 'ADD_POSITION_RATIO']
        }
        
        for param in key_params.get(file_path, []):
            if f'config.{param}' in content:
                print(f"✅ 使用 config.{param}")
            else:
                print(f"❌ 未使用 config.{param}")
                all_good = False
        
        # 检查硬编码残留
        hardcoded_patterns = [r'=\s*10000\b', r'=\s*0\.005\b', r'=\s*0\.4\b', r'=\s*0\.01\b', r'=\s*100\b']
        hardcoded_found = []
        for pattern in hardcoded_patterns:
            if re.search(pattern, content):
                # 检查是否在注释中
                lines = content.split('\n')
                for i, line in enumerate(lines):
                    if re.search(pattern, line) and not line.strip().startswith('#'):
                        hardcoded_found.append(f"行{i+1}: {line.strip()}")
        
        if hardcoded_found:
            print("🚨 发现硬编码残留:")
            for issue in hardcoded_found[:3]:  # 只显示前3个
                print(f"   {issue}")
            all_good = False
        else:
            print("✅ 无硬编码残留")
    
    return all_good

def main():
    """运行终极修复"""
    print("🚀 启动终极修复 - 彻底解决所有问题")
    print("="*60)
    
    # 1. 创建完整配置
    create_comprehensive_config()
    
    # 2. 深度修复文件
    success1 = deep_fix_accurate_backtest()
    success2 = deep_fix_comprehensive_validation()
    
    # 3. 验证修复效果
    all_fixed = verify_complete_fix()
    
    print(f"\n🎯 终极修复结果:")
    print("="*40)
    if all_fixed:
        print("🎉 所有参数不一致问题已彻底解决!")
        print("✅ 所有文件都正确导入和使用配置")
        print("✅ 所有硬编码已消除")
        print("✅ 统一参数系统完全建立")
    else:
        print("⚠️  仍有问题需要手动修复")
        print("💡 建议手动检查上述报告中提到的具体问题")
    
    print(f"\n🚀 现在运行智能检查:")
    print("./smart_new_chat.sh")

if __name__ == "__main__":
    main()
