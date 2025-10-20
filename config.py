
class Config:
    def __init__(self):
        # 交易配置
        self.settings = {
            'initial_balance': 10000,
            'trade_amount': 1000,
            'max_position_size': 5000,
            'stop_loss': 0.05,
            'take_profit': 0.10
        }
        
        # 策略配置
        self.entry_filters = {
            'min_signal_strength': 0.3,
            'max_daily_trades': 10,
            'cooling_period': 30
        }
        
        # AI配置
        self.ai_strategy = {
            'lookback_period': 20,
            'prediction_threshold': 0.6
        }
        
        # 回测配置
        self.backtest = {
            'commission': 0.001,
            'slippage': 0.002
        }
        
        # 横盘退出配置 - 新增
        self.SIDEWAYS_EXIT_CONFIG = {
            'enabled': True,
            'max_sideways_bars': 50,
            'exit_on_sideways': True
        }
        
        # 风险配置 - 新增
        self.RISK_CONFIG = {
            'max_drawdown': 0.20,
            'daily_loss_limit': 0.05,
            'position_sizing': 'fixed_fraction'
        }
        
        # 高级AI配置 - 新增
        self.advanced_ai = {
            'model_path': 'models/ai_model.h5',
            'training_interval': 100,
            'retrain_on_update': True
        }
    
    def __getitem__(self, key):
        return getattr(self, key)

config = Config()

# 新增交易配置
TRADING_CONFIG = {
    'initial_capital': 10000,
    'leverage': 100,
    'first_position_ratio': 0.005,
    'add_position_ratio': 0.4,
    'max_loss_per_trade': 0.01
}

# 新增交易所配置
EXCHANGE_CONFIG = {
    'api_key': 'YOUR_API_KEY_HERE',
    'secret': 'YOUR_SECRET_HERE',
    'exchange': 'binance',
    'sandbox': True,  # 测试模式
    'timeout': 30000
}

# 新增交易配置
TRADING_CONFIG = {
    'initial_capital': 10000,
    'leverage': 100,
    'first_position_ratio': 0.005,
    'add_position_ratio': 0.4,
    'max_loss_per_trade': 0.01
}

# 新增交易所配置
EXCHANGE_CONFIG = {
    'api_key': '85dc6ecb-f43f-48a6-89c9-9d5002104d87',
    'secret': '948F0CFE2B2EF19CCCDAD93BF8E5473C',
    'exchange': 'binance',
    'sandbox': True,  # 测试模式
    'timeout': 30000
}

# 新增横盘退出配置
SIDEWAYS_EXIT_CONFIG = {
    'enabled': True,
    'max_sideways_bars': 50,
    'exit_on_sideways': True
}

# 新增动态止盈配置
DYNAMIC_TAKE_PROFIT = {
    'enabled': True,
    'min_profit_threshold': 0.02,
    'max_profit_threshold': 0.10,
    'adjustment_factor': 0.5
}

# 新增入场过滤器配置
ENTRY_FILTERS_CONFIG = {
    'min_signal_strength': 0.3,
    'max_daily_trades': 10,
    'cooling_period': 30,
    'volume_filter': True,
    'min_volume_ratio': 1.2,
    'volatility_filter': True,
    'max_volatility': 0.05
}
