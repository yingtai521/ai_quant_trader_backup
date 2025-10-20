"""
创建兼容性补丁文件，解决所有导入问题
"""

def create_config_compatibility():
    """创建config_compatibility.py解决导入问题"""
    compatibility_code = '''
"""
配置兼容性补丁
解决从config直接导入SIDEWAYS_EXIT_CONFIG和RISK_CONFIG的问题
"""

from config import config

# 提供直接导入的兼容性
SIDEWAYS_EXIT_CONFIG = config.SIDEWAYS_EXIT_CONFIG
RISK_CONFIG = config.RISK_CONFIG

print("✅ 配置兼容性补丁已加载")
'''

    with open('config_compatibility.py', 'w') as f:
        f.write(compatibility_code)
    
    print("✅ 已创建config_compatibility.py")

def patch_ai_strategy():
    """为ai_strategy.py创建补丁版本"""
    try:
        with open('ai_strategy.py', 'r') as f:
            content = f.read()
        
        # 替换导入语句
        if 'from config import SIDEWAYS_EXIT_CONFIG' in content:
            patched_content = content.replace(
                'from config import SIDEWAYS_EXIT_CONFIG, RISK_CONFIG',
                'from config_compatibility import SIDEWAYS_EXIT_CONFIG, RISK_CONFIG'
            )
        else:
            # 如果已经修复过，确保使用正确的导入
            patched_content = content
        
        with open('ai_strategy_patched.py', 'w') as f:
            f.write(patched_content)
        
        print("✅ 已创建ai_strategy_patched.py")
        return True
    except Exception as e:
        print(f"❌ 创建ai_strategy补丁失败: {e}")
        return False

def patch_trade_engine():
    """为trade_engine.py创建补丁版本"""
    try:
        with open('trade_engine.py', 'r') as f:
            content = f.read()
        
        # 替换导入语句
        if 'from config import RISK_CONFIG' in content:
            patched_content = content.replace(
                'from config import RISK_CONFIG',
                'from config_compatibility import RISK_CONFIG'
            )
        else:
            patched_content = content
        
        with open('trade_engine_patched.py', 'w') as f:
            f.write(patched_content)
        
        print("✅ 已创建trade_engine_patched.py")
        return True
    except Exception as e:
        print(f"❌ 创建trade_engine补丁失败: {e}")
        return False

def create_unified_system():
    """创建统一的系统入口点"""
    unified_code = '''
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
'''

    with open('run_unified_system.py', 'w') as f:
        f.write(unified_code)
    
    print("✅ 已创建run_unified_system.py")

if __name__ == "__main__":
    print("🔧 创建兼容性补丁...")
    print("=" * 50)
    
    create_config_compatibility()
    patch_ai_strategy()
    patch_trade_engine()
    create_unified_system()
    
    print("\n" + "=" * 50)
    print("🎯 补丁创建完成！")
    print("💡 运行以下命令测试统一系统:")
    print("   python3 run_unified_system.py")
