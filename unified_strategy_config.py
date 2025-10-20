"""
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

# 横盘退出配置 - 已更新为更短的时间周期
CONSOLIDATION_LOW_VOL = 12            # 低波动横盘时间: 12小时
CONSOLIDATION_MEDIUM_VOL = 6          # 中波动横盘时间: 6小时  
CONSOLIDATION_HIGH_VOL = 3            # 高波动横盘时间: 3小时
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
        'confidence_threshold': CONFIDENCE_THRESHOLD,
        'consolidation_low_vol': CONSOLIDATION_LOW_VOL,
        'consolidation_medium_vol': CONSOLIDATION_MEDIUM_VOL,
        'consolidation_high_vol': CONSOLIDATION_HIGH_VOL,
        'volatility_threshold_low': VOLATILITY_THRESHOLD_LOW,
        'volatility_threshold_medium': VOLATILITY_THRESHOLD_MEDIUM,
        'add_position_times': ADD_POSITION_TIMES,
        'add_position_intervals': ADD_POSITION_INTERVALS,
        'trailing_stop_1': TRAILING_STOP_1,
        'trailing_stop_2': TRAILING_STOP_2
    }
