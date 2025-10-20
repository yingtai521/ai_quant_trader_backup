"""
修复剩余的硬编码残留问题
"""

import os
import re

def fix_comprehensive_validation_remaining():
    """修复 comprehensive_strategy_validation.py 的残留问题"""
    print("🔧 修复 comprehensive_strategy_validation.py 残留硬编码...")
    
    if not os.path.exists('comprehensive_strategy_validation.py'):
        print("❌ 文件不存在")
        return False
    
    with open('comprehensive_strategy_validation.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 修复加仓比例硬编码
    if 'self.add_position_ratio = 0.4' in content:
        content = content.replace(
            'self.add_position_ratio = 0.4',
            'self.add_position_ratio = config.ADD_POSITION_RATIO'
        )
        print("✅ 修复加仓比例硬编码")
    
    # 修复其他可能的硬编码
    fixes = [
        # 修复加仓间隔硬编码
        (r'self\.add_position_intervals\s*=\s*\[0\.005,\s*0\.01,\s*0\.015,\s*0\.02,\s*0\.025\]',
         'self.add_position_intervals = config.ADD_POSITION_INTERVALS'),
        # 修复追踪止盈硬编码
        (r'self\.trailing_stop_1\s*=\s*0\.03',
         'self.trailing_stop_1 = config.TRAILING_STOP_1'),
        (r'self\.trailing_stop_2\s*=\s*0\.07', 
         'self.trailing_stop_2 = config.TRAILING_STOP_2'),
        # 修复横盘退出硬编码
        (r'self\.consolidation_low_vol\s*=\s*48',
         'self.consolidation_low_vol = config.CONSOLIDATION_LOW_VOL'),
        (r'self\.consolidation_medium_vol\s*=\s*36',
         'self.consolidation_medium_vol = config.CONSOLIDATION_MEDIUM_VOL'),
        (r'self\.consolidation_high_vol\s*=\s*24',
         'self.consolidation_high_vol = config.CONSOLIDATION_HIGH_VOL'),
        # 修复波动阈值硬编码
        (r'self\.volatility_threshold_low\s*=\s*0\.01',
         'self.volatility_threshold_low = config.VOLATILITY_THRESHOLD_LOW'),
        (r'self\.volatility_threshold_medium\s*=\s*0\.03',
         'self.volatility_threshold_medium = config.VOLATILITY_THRESHOLD_MEDIUM'),
        (r'self\.volatility_threshold\s*=\s*0\.02',
         'self.volatility_threshold = config.VOLATILITY_THRESHOLD'),
        (r'self\.confidence_threshold\s*=\s*0\.40',
         'self.confidence_threshold = config.CONFIDENCE_THRESHOLD')
    ]
    
    fixed_count = 0
    for pattern, replacement in fixes:
        if re.search(pattern, content):
            content = re.sub(pattern, replacement, content)
            fixed_count += 1
            print(f"✅ 修复: {pattern}")
    
    # 保存修复后的文件
    with open('comprehensive_strategy_validation.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"✅ 完成 {fixed_count} 处修复")
    return fixed_count > 0

def fix_accurate_backtest_missing():
    """修复 accurate_backtest.py 缺失的配置使用"""
    print("🔧 修复 accurate_backtest.py 缺失的配置...")
    
    if not os.path.exists('accurate_backtest.py'):
        print("❌ 文件不存在")
        return False
    
    with open('accurate_backtest.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 添加缺失的加仓比例配置
    if 'self.add_position_ratio = 0.4' in content:
        content = content.replace(
            'self.add_position_ratio = 0.4',
            'self.add_position_ratio = config.ADD_POSITION_RATIO'
        )
        print("✅ 修复加仓比例配置")
    
    # 检查并修复其他缺失的配置
    fixes = [
        # 在 __init__ 方法中添加缺失的配置
        (r'self\.max_loss_per_trade\s*=\s*0\.01',
         'self.max_loss_per_trade = config.MAX_LOSS_PER_TRADE'),
        (r'self\.leverage\s*=\s*100',
         'self.leverage = config.LEVERAGE')
    ]
    
    fixed_count = 0
    for pattern, replacement in fixes:
        if re.search(pattern, content):
            content = re.sub(pattern, replacement, content)
            fixed_count += 1
            print(f"✅ 修复: {pattern}")
    
    # 保存修复后的文件
    with open('accurate_backtest.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"✅ 完成 {fixed_count} 处修复")
    return fixed_count > 0

def update_config_file():
    """更新配置文件，确保所有需要的参数都存在"""
    print("📝 更新配置文件...")
    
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
'''
    
    with open('unified_strategy_config.py', 'w', encoding='utf-8') as f:
        f.write(config_content)
    
    print("✅ 配置文件已更新")

def main():
    """运行最终修复"""
    print("🚀 运行最终残留问题修复...")
    print("="*50)
    
    update_config_file()
    success1 = fix_comprehensive_validation_remaining()
    success2 = fix_accurate_backtest_missing()
    
    print(f"\n🎯 修复结果:")
    print(f"comprehensive_strategy_validation.py: {'✅ 成功' if success1 else '❌ 无变化'}")
    print(f"accurate_backtest.py: {'✅ 成功' if success2 else '❌ 无变化'}")
    
    print(f"\n💡 建议运行验证检查:")
    print("./smart_new_chat.sh")

if __name__ == "__main__":
    main()
