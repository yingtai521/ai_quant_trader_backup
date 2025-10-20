
"""
统一量化交易系统入口点
使用补丁解决所有兼容性问题
"""

import sys
import os

# 添加当前目录到路径
sys.path.append(os.path.dirname(__file__))

print("🚀 启动统一量化交易系统")
print("=" * 50)

try:
    # 首先加载兼容性补丁
    from config_compatibility import *
    print("✅ 配置兼容性补丁加载成功")
    
    # 导入核心模块
    from config import Config
    from ai_strategy_patched import AIStrategy
    from trade_engine_patched import TradeEngine
    from backtest import Backtest
    from data_loader import DataLoader
    
    print("✅ 所有核心模块导入成功")
    
    # 初始化系统
    config = Config()
    strategy = AIStrategy(config)
    engine = TradeEngine(config)
    data_loader = DataLoader(config)
    
    print("✅ 系统初始化完成")
    
    # 运行简单测试
    test_data = [100, 101, 102, 103, 104, 105]
    signal = strategy.should_open_position(test_data, 105)
    print(f"✅ AI策略信号测试: {signal}")
    
    print("=" * 50)
    print("🎉 统一系统启动成功！")
    print("💡 现在可以运行: python3 run_unified_system.py")
    
except Exception as e:
    print(f"❌ 系统启动失败: {e}")
    import traceback
    traceback.print_exc()
