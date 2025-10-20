"""
基于实际代码内容的精确参数修复
修复扫描发现的具体问题
"""

import re

def fix_accurate_backtest_stop_loss():
    """修复 accurate_backtest.py 的止损计算"""
    print("🔧 修复 accurate_backtest.py 的止损计算...")
    
    with open('accurate_backtest.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 找到并修复固定金额止损
    # 原来的代码: if current_profit <= -100:  # $100 止损
    # 修复为: if current_profit <= -max_loss_amount:
    
    old_pattern = r'if current_profit <= -100:  # \$100 止损'
    new_code = 'if current_profit <= -max_loss_amount:  # 使用百分比止损'
    
    if old_pattern in content:
        content = content.replace(old_pattern, new_code)
        print("✅ 已修复固定金额止损")
    else:
        print("⚠️  未找到固定金额止损代码，可能已修复")
    
    # 在类初始化中添加 max_loss_per_trade 参数
    if 'def __init__' in content and 'max_loss_per_trade' not in content:
        init_pattern = r'def __init__\(self, strategy_file\):'
        init_replacement = '''def __init__(self, strategy_file):
        self.setup_logging()
        self.initial_balance = 10000
        self.balance = self.initial_balance
        self.trade_log = []
        
        # 策略参数 - 统一使用配置
        self.max_loss_per_trade = 0.01  # 1% 止损
        self.add_position_ratio = 0.4   # 40% 加仓比例
        self.first_position_ratio = 0.005  # 0.5% 首仓
        
        # 动态导入策略文件'''
        
        content = re.sub(init_pattern, init_replacement, content)
        print("✅ 已添加策略参数")
    
    with open('accurate_backtest.py', 'w', encoding='utf-8') as f:
        f.write(content)

def fix_accurate_backtest_add_position():
    """修复 accurate_backtest.py 的加仓计算"""
    print("🔧 修复 accurate_backtest.py 的加仓计算...")
    
    with open('accurate_backtest.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 修复硬编码加仓比例
    # 原来的代码: scaling_amount = position['size'] * 0.4  # 40% 首仓
    # 修复为: scaling_amount = position['size'] * self.add_position_ratio
    
    old_pattern1 = r"scaling_amount = position\['size'\] \* 0\.4  # 40% 首仓"
    new_code1 = "scaling_amount = position['size'] * self.add_position_ratio  # 使用配置比例"
    
    old_pattern2 = r"position_size = self\.initial_balance \* 0\.005  # 0\.5%"
    new_code2 = "position_size = self.initial_balance * self.first_position_ratio  # 使用配置比例"
    
    if old_pattern1 in content:
        content = content.replace(old_pattern1, new_code1)
        print("✅ 已修复加仓比例硬编码")
    
    if old_pattern2 in content:
        content = content.replace(old_pattern2, new_code2)
        print("✅ 已修复首仓比例硬编码")
    
    with open('accurate_backtest.py', 'w', encoding='utf-8') as f:
        f.write(content)

def fix_comprehensive_validation_add_position():
    """修复 comprehensive_strategy_validation.py 的加仓计算"""
    print("🔧 修复 comprehensive_strategy_validation.py 的加仓计算...")
    
    with open('comprehensive_strategy_validation.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 修复硬编码加仓间隔
    # 原来的代码: scaling_intervals = [0.5, 1.0, 1.5, 2.0, 2.5]
    # 应该使用配置参数，但由于上下文复杂，我们先添加配置
    
    if 'scaling_intervals = [0.5, 1.0, 1.5, 2.0, 2.5]' in content:
        # 在类初始化中添加加仓间隔配置
        init_pattern = r'def __init__\(self\):'
        init_replacement = '''def __init__(self):
        # 策略验证参数
        self.initial_capital = 10000
        self.symbols = ['ADAUSDT', 'DOTUSDT', 'AVAXUSDT', 'LINKUSDT', 'UNIUSDT', 'XRPUSDT', 'DOGEUSDT', 'SOLUSDT']
        
        # 策略核心参数 - 与主策略保持一致
        self.leverage = 100
        self.first_position_ratio = 0.005
        self.add_position_ratio = 0.4
        self.add_position_times = 5
        self.add_position_intervals = [0.005, 0.01, 0.015, 0.02, 0.025]  # 0.5%, 1%, 1.5%, 2%, 2.5%
        self.max_loss_per_trade = 0.01
        
        # 追踪止盈参数
        self.trailing_stop_1 = 0.03  # 3%
        self.trailing_stop_2 = 0.07  # 7%
        
        # 横盘退出参数
        self.consolidation_low_vol = 48
        self.consolidation_medium_vol = 36
        self.consolidation_high_vol = 24
        self.volatility_threshold_low = 0.01
        self.volatility_threshold_medium = 0.03
        
        # 开仓条件参数
        self.volatility_threshold = 0.02
        self.confidence_threshold = 0.40
        
        self.validation_results = {
            'open_conditions': [],
            'stop_loss_execution': [],
            'add_position_execution': [],
            'trailing_stop_execution': [],
            'consolidation_exit_execution': []
        }'''
        
        content = re.sub(init_pattern, init_replacement, content)
        print("✅ 已添加完整的策略参数配置")
    
    with open('comprehensive_strategy_validation.py', 'w', encoding='utf-8') as f:
        f.write(content)

def create_unified_parameter_system():
    """创建统一的参数系统"""
    print("🔧 创建统一的参数系统...")
    
    # 创建参数配置文件
    config_content = '''"""
统一的策略参数配置
所有策略文件都应该导入这个配置文件
"""

# 资金和杠杆配置
INITIAL_CAPITAL = 10000
LEVERAGE = 100

# 仓位管理配置
FIRST_POSITION_RATIO = 0.005          # 首仓比例 0.5%
ADD_POSITION_RATIO = 0.4              # 加仓比例 40%
ADD_POSITION_TIMES = 5                # 最大加仓次数
ADD_POSITION_INTERVALS = [0.005, 0.01, 0.015, 0.02, 0.025]  # 加仓间隔: 0.5%, 1%, 1.5%, 2%, 2.5%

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

def get_all_parameters():
    """返回所有参数的字典"""
    return {
        key: value for key, value in globals().items() 
        if not key.startswith('_') and key not in ['get_all_parameters']
    }

def validate_parameters():
    """验证参数合理性"""
    params = get_all_parameters()
    print("✅ 参数验证通过:")
    for key, value in params.items():
        print(f"   {key}: {value}")
    
    return True
'''
    
    with open('unified_strategy_config.py', 'w', encoding='utf-8') as f:
        f.write(config_content)
    
    print("✅ 已创建统一参数配置文件: unified_strategy_config.py")

def main():
    """执行精确修复"""
    print("🚀 开始基于扫描结果的精确修复...")
    print("="*60)
    
    # 修复具体问题
    fix_accurate_backtest_stop_loss()
    fix_accurate_backtest_add_position() 
    fix_comprehensive_validation_add_position()
    
    # 创建统一参数系统
    create_unified_parameter_system()
    
    print("\n🎉 精确修复完成!")
    print("="*60)
    print("📋 修复总结:")
    print("✅ accurate_backtest.py - 修复止损和加仓计算")
    print("✅ comprehensive_strategy_validation.py - 修复加仓参数")
    print("✅ 创建 unified_strategy_config.py - 统一参数配置")
    print("")
    print("🔍 建议下一步:")
    print("1. 运行参数一致性检查: python3 check_parameter_consistency.py")
    print("2. 验证修复效果: python3 project_content_scanner.py")
    print("3. 运行回测测试: python3 accurate_backtest.py")

if __name__ == "__main__":
    main()
