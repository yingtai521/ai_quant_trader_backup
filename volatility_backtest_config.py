# 动态波动率横盘退出回测配置
BACKTEST_CONFIG = {
    "symbols": ["ADAUSDT", "DOTUSDT", "AVAXUSDT", "LINKUSDT", "UNIUSDT", "XRPUSDT", "DOGEUSDT", "SOLUSDT"],
    
    # 测试不同时间周期
    "timeframes": ["1h", "2h", "4h", "6h", "12h"],
    
    # 测试不同数据量
    "data_periods": {
        "short": 30,      # 30天 - 短期趋势
        "medium": 90,     # 90天 - 中期趋势  
        "long": 180,      # 180天 - 长期趋势
        "extended": 365   # 365天 - 完整周期
    },
    
    # 波动率参数测试
    "volatility_params": {
        "low_vol": {"threshold": 0.02, "time": 2.0},
        "medium_vol": {"threshold": 0.05, "time": 4.0},
        "high_vol": {"threshold": 0.08, "time": 6.0},
        "aggressive": {"threshold": 0.015, "time": 1.5},
        "conservative": {"threshold": 0.1, "time": 8.0}
    },
    
    # 性能监控指标
    "metrics": [
        "total_return", "win_rate", "profit_factor", "sharpe_ratio",
        "max_drawdown", "avg_profit", "avg_loss", "consolidation_exit_ratio",
        "volatility_adaptive_success_rate"
    ]
}
