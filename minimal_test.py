"""
最小化测试 - 验证核心功能
"""

print("🔧 最小化功能测试")
print("=" * 40)

# 测试1: 配置系统
try:
    from config import Config
    config = Config()
    print("✅ 配置系统: 正常")
    print(f"   初始资金: ${config.settings['initial_balance']}")
except Exception as e:
    print(f"❌ 配置系统: 失败 - {e}")

# 测试2: 数据加载
try:
    from data_loader import DataLoader
    loader = DataLoader(config)
    print("✅ 数据加载: 正常")
except Exception as e:
    print(f"❌ 数据加载: 失败 - {e}")

# 测试3: AI策略
try:
    from ai_strategy import AIStrategy
    strategy = AIStrategy(config)
    print("✅ AI策略: 正常")
    
    # 简单测试
    test_data = [100, 101, 102, 103, 104, 105]
    result = strategy.should_open_position(test_data, 105)
    print(f"   AI信号: {result}")
except Exception as e:
    print(f"❌ AI策略: 失败 - {e}")

# 测试4: 交易引擎
try:
    from trade_engine import TradeEngine
    engine = TradeEngine(config)
    print("✅ 交易引擎: 正常")
except Exception as e:
    print(f"❌ 交易引擎: 失败 - {e}")

print("=" * 40)
print("📊 测试完成")
