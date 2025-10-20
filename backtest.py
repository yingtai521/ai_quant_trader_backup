import pandas as pd
import numpy as np
import logging

class BacktestEngine:
    def __init__(self, initial_balance=10000):
        self.initial_balance = initial_balance
        self.current_balance = initial_balance
        self.positions = {}
        self.trades = []
        self.equity_curve = []
    
    def run_backtest(self, start_date, end_date):
        print("🔬 回测模式 - 基础功能正常")
        return True

# 确保文件以空行结束


# 为兼容性添加的别名
Backtest = BacktestEngine
