# 回测配置参数
BACKTEST_CONFIG = {
    # 回测规模
    'total_cycles': 10000,           # 总回测周期数
    'coins_to_test': ['ADAUSDT', 'DOTUSDT', 'AVAXUSDT', 'LINKUSDT', 
                     'UNIUSDT', 'XRPUSDT', 'DOGEUSDT', 'SOLUSDT'],
    
    # 市场环境模拟
    'volatility_range': [0.01, 0.5],  # 波动率范围 %
    'trend_strength_range': [0.001, 0.1],  # 趋势强度范围
    
    # 验证重点
    'validate_consolidation_exit': True,     # 验证横盘退出
    'validate_trailing_stop': True,          # 验证追踪止盈
    'validate_position_sizing': True,        # 验证仓位管理
    'validate_stop_loss': True,              # 验证止损
    'validate_scaling': True,                # 验证加仓逻辑
    
    # 日志设置
    'log_level': 'INFO',
    'save_detailed_logs': True,
    'generate_reports': True
}

# 策略参数验证范围
STRATEGY_PARAMS = {
    'volatility_threshold': 0.02,
    'confidence_threshold': 0.40,
    'position_size_percent': 0.5,
    'max_loss_per_trade': 100,
    'scaling_intervals': [0.5, 1.0, 1.5, 2.0, 2.5],
    'scaling_amount_percent': 0.4
}
