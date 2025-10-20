# 读取文件内容
with open('accurate_backtest.py', 'r') as f:
    content = f.read()

# 在现有的 __init__ 方法中添加参数
init_start = "    def __init__(self, strategy_file):"
init_with_params = '''    def __init__(self, strategy_file):
        self.setup_logging()
        self.initial_balance = config.INITIAL_CAPITAL
        self.balance = self.initial_balance
        self.trade_log = []
        
        # 导入统一策略参数
        from unified_strategy_config import (
            INITIAL_CAPITAL, LEVERAGE, FIRST_POSITION_RATIO, ADD_POSITION_RATIO,
            MAX_LOSS_PER_TRADE, VOLATILITY_THRESHOLD, CONFIDENCE_THRESHOLD,
            ADD_POSITION_TIMES, ADD_POSITION_INTERVALS,
            CONSOLIDATION_LOW_VOL, CONSOLIDATION_MEDIUM_VOL, CONSOLIDATION_HIGH_VOL
        )
        
        # 设置策略参数
        self.initial_capital = INITIAL_CAPITAL
        self.leverage = LEVERAGE
        self.first_position_ratio = FIRST_POSITION_RATIO
        self.add_position_ratio = ADD_POSITION_RATIO
        self.max_loss_per_trade = MAX_LOSS_PER_TRADE
        self.volatility_threshold = VOLATILITY_THRESHOLD
        self.confidence_threshold = CONFIDENCE_THRESHOLD
        self.add_position_times = ADD_POSITION_TIMES
        self.add_position_intervals = ADD_POSITION_INTERVALS
        self.consolidation_low_vol = CONSOLIDATION_LOW_VOL
        self.consolidation_medium_vol = CONSOLIDATION_MEDIUM_VOL
        self.consolidation_high_vol = CONSOLIDATION_HIGH_VOL
        
        # 动态导入策略文件
        self.strategy = self.load_strategy(strategy_file)'''

# 替换初始化方法
content = content.replace("    def __init__(self, strategy_file):\n        self.setup_logging()\n        self.initial_balance = config.INITIAL_CAPITAL\n        self.balance = self.initial_balance\n        self.trade_log = []\n        \n        # 动态导入策略文件\n        self.strategy = self.load_strategy(strategy_file)", init_with_params)

# 保存修复后的文件
with open('accurate_backtest.py', 'w') as f:
    f.write(content)

print("✅ 已修复参数初始化")
