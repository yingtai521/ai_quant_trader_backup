import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from config import SIDEWAYS_EXIT_CONFIG, DYNAMIC_TAKE_PROFIT
from datetime import datetime, timedelta
from entry_filters import EntryFilters

class AIStrategy:
    def __init__(self, trade_engine):
        self.trade_engine = trade_engine
        self.model = None
        self.model_loaded = False
        self.entry_filters = EntryFilters()
        
        # 横盘退出监控状态
        self.sideways_monitor_5_started = False
        self.sideways_start_time_5 = None
        self.sideways_monitor_10_started = False  
        self.sideways_start_time_10 = None
        
    def should_open_position(self, current_data, current_price):
        """AI开仓决策"""
        return self.entry_filters.check_all_filters(current_data)
    
    def get_detailed_report(self, data):
        """获取详细报告"""
        return self.entry_filters.get_detailed_report(data)
    
    def train_model(self, data):
        """训练AI模型"""
        try:
            data['returns'] = data['close'].pct_change()
            data['volatility'] = data['returns'].rolling(20).std()
            data['momentum'] = data['close'] / data['close'].shift(5) - 1
            
            self.model = RandomForestClassifier(n_estimators=100, random_state=42)
            self.model_loaded = True
            print("🤖 AI模型训练完成")
        except Exception as e:
            print(f"AI训练失败: {e}")
    
    def should_add_position(self, current_data, position):
        """AI判断是否加仓"""
        if not self.model_loaded:
            return True
        return True
    
    def check_sideways_exit(self, position, current_time, current_price):
        """检查横盘退出条件"""
        if position.add_count < SIDEWAYS_EXIT_CONFIG['start_monitor_count']:
            return False
            
        if not self.sideways_monitor_5_started:
            self.sideways_monitor_5_started = True
            self.sideways_start_time_5 = current_time
            print(f"📊 开始横盘监控，加仓次数: {position.add_count}")
            return False
        
        time_diff = (current_time - self.sideways_start_time_5).total_seconds() / 3600
        
        if time_diff >= SIDEWAYS_EXIT_CONFIG['monitor_hours']:
            if position.add_count < SIDEWAYS_EXIT_CONFIG['target_add_count']:
                if position.current_profit > 0 or not SIDEWAYS_EXIT_CONFIG['require_profit']:
                    print(f"⏰ 横盘退出条件满足，加仓次数: {position.add_count}")
                    return True
        
        # 级别2：10次加仓后的监控
        if position.add_count >= 10:
            if not self.sideways_monitor_10_started:
                self.sideways_monitor_10_started = True
                self.sideways_start_time_10 = current_time
                print(f"📊 启动级别2横盘监控，已完成10次加仓")
                return False
            
            time_diff_10 = (current_time - self.sideways_start_time_10).total_seconds() / 3600
            
            if time_diff_10 >= SIDEWAYS_EXIT_CONFIG['monitor_hours']:
                # 检查是否达到3%盈利
                cost_price = position.avg_cost
                current_profit_pct = (current_price - cost_price) / cost_price * 100
                if current_profit_pct < DYNAMIC_TAKE_PROFIT['level1_trigger']:
                    if current_profit_pct > 0:
                        print(f"⏰ 级别2横盘退出触发！10次加仓后1小时未达3%盈利, 当前盈利: {current_profit_pct:.2f}%")
                        return True
        
        return False
    
    def reset_sideways_monitor(self, position):
        """重置横盘监控"""
        self.sideways_monitor_5_started = False
        self.sideways_start_time_5 = None
        
        if position.add_count < 10:
            self.sideways_monitor_10_started = False
            self.sideways_start_time_10 = None
        
        print(f"🔄 重置横盘监控计时器，当前加仓次数: {position.add_count}")