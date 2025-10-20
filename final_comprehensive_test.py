"""
最终全面测试 - 验证所有修复
"""

print("🔧 最终全面测试")
print("=" * 50)

# 测试1: 配置系统
try:
    from config import Config
    config = Config()
    print("✅ 配置系统: 正常")
    print(f"   - 初始资金: ${config.settings['initial_balance']}")
    print(f"   - 横盘配置: {config.SIDEWAYS_EXIT_CONFIG}")
    print(f"   - 风险配置: {config.RISK_CONFIG}")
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
    
    # 测试AI信号
    test_data = [100, 101, 102, 103, 104, 105]
    result = strategy.should_open_position(test_data, 105)
    print(f"   - AI信号: {result}")
except Exception as e:
    print(f"❌ AI策略: 失败 - {e}")

# 测试4: 交易引擎
try:
    from trade_engine import TradeEngine
    engine = TradeEngine(config)
    print("✅ 交易引擎: 正常")
except Exception as e:
    print(f"❌ 交易引擎: 失败 - {e}")

# 测试5: 回测系统
try:
    from backtest import Backtest
    from config import Config
    
    config = Config()
    
    # 创建测试策略
    class TestStrategy:
        def should_open_position(self, data, price):
            # 简单策略：价格高于历史平均就买入
            avg_price = sum(data[-5:]) / 5
            if price > avg_price:
                return True, 0.7, f"价格{price} > 平均{avg_price:.2f}"
            return False, 0.3, "观望"
    
    strategy = TestStrategy()
    backtest = Backtest(strategy, config)
    print("✅ 回测系统: 正常")
    
    # 运行简单回测
    test_prices = [100 + i * 2 + (i % 10) for i in range(100)]  # 模拟价格数据
    results = backtest.run(test_prices, 10000)
    print(f"   - 回测完成: 收益率 {results['total_return']:.2f}%")
    
except Exception as e:
    print(f"❌ 回测系统: 失败 - {e}")

print("=" * 50)
print("🎯 测试完成！")

# 运行已知可用的策略验证
print("\n🚀 运行已知工作策略验证...")
try:
    exec(open('working_strategy_backtest.py').read())
except Exception as e:
    print(f"⚠️  工作策略验证失败: {e}")
