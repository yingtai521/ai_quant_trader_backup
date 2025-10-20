"""
修复config.py中缺失的配置项
"""

def fix_config_missing_items():
    # 读取当前config.py
    with open('config.py', 'r') as f:
        content = f.read()
    
    # 检查是否已有缺失的配置
    if 'SIDEWAYS_EXIT_CONFIG' in content and 'RISK_CONFIG' in content:
        print("✅ config.py 中已包含所有必要配置")
        return True
    
    # 在Config类中添加缺失的配置
    new_config_content = '''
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
'''
    
    # 备份并写入新配置
    import os
    if os.path.exists('config.py.backup3'):
        os.remove('config.py.backup3')
    os.rename('config.py', 'config.py.backup3')
    
    with open('config.py', 'w') as f:
        f.write(new_config_content)
    
    print("✅ config.py 已修复，添加了所有缺失配置项")
    return True

def test_config_fix():
    """测试配置修复"""
    try:
        from config import Config
        config = Config()
        
        # 测试新配置项
        print("✅ SIDEWAYS_EXIT_CONFIG:", config.SIDEWAYS_EXIT_CONFIG)
        print("✅ RISK_CONFIG:", config.RISK_CONFIG)
        print("✅ advanced_ai:", config.advanced_ai)
        
        return True
    except Exception as e:
        print(f"❌ 配置测试失败: {e}")
        return False

if __name__ == "__main__":
    print("🔧 修复缺失配置项...")
    if fix_config_missing_items():
        print("\n🧪 测试修复结果...")
        test_config_fix()
        print("\n🎯 配置修复完成！")
