"""
AI量化交易项目完整修复测试
修复entry_filters.py配置引用问题并验证策略
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

def fix_entry_filters():
    """修复entry_filters.py中的配置引用错误"""
    
    # 读取原始文件
    with open('entry_filters.py', 'r') as f:
        content = f.read()
    
    # 修复配置引用 - 将short_term_enhance改为正确的配置节
    fixes = {
        "self.config['short_term_enhance']['min_signal_strength']": 
        "self.config['entry_filters']['min_signal_strength']",
        
        "self.config['short_term_enhance']['max_daily_trades']": 
        "self.config['entry_filters']['max_daily_trades']",
        
        "self.config['short_term_enhance']['cooling_period']": 
        "self.config['entry_filters']['cooling_period']"
    }
    
    fixed_content = content
    for old, new in fixes.items():
        fixed_content = fixed_content.replace(old, new)
    
    # 保存修复后的文件
    with open('entry_filters_fixed.py', 'w') as f:
        f.write(fixed_content)
    
    print("✅ entry_filters.py配置引用已修复")
    return fixed_content

def test_basic_import():
    """测试基础模块导入"""
    try:
        from config import Config
        print("✅ config.py 导入成功")
        return True
    except Exception as e:
        print(f"❌ config.py 导入失败: {e}")
        return False

def test_entry_filters_import():
    """测试修复后的entry_filters导入"""
    try:
        # 先备份原始文件
        if os.path.exists('entry_filters.py.bak'):
            os.remove('entry_filters.py.bak')
        os.rename('entry_filters.py', 'entry_filters.py.bak')
        
        # 使用修复后的内容
        fixed_content = fix_entry_filters()
        with open('entry_filters.py', 'w') as f:
            f.write(fixed_content)
        
        from entry_filters import EntryFilters
        print("✅ entry_filters.py 导入成功")
        return True
    except Exception as e:
        print(f"❌ entry_filters.py 导入失败: {e}")
        # 恢复备份
        if os.path.exists('entry_filters.py.bak'):
            os.rename('entry_filters.py.bak', 'entry_filters.py')
        return False

def test_ai_strategy():
    """测试AI策略"""
    try:
        from ai_strategy import AIStrategy
        from config import Config
        
        config = Config()
        strategy = AIStrategy(config)
        print("✅ AI策略初始化成功")
        
        # 测试简单数据
        test_data = [100, 101, 102, 103, 104, 105]
        result = strategy.should_open_position(test_data, 105)
        print(f"✅ AI策略信号测试: {result}")
        return True
    except Exception as e:
        print(f"❌ AI策略测试失败: {e}")
        return False

def run_simple_backtest():
    """运行简单回测验证"""
    try:
        from backtest import Backtest
        from config import Config
        from ai_strategy import AIStrategy
        
        config = Config()
        strategy = AIStrategy(config)
        backtest = Backtest(strategy, config)
        
        # 生成测试数据
        import random
        prices = [100 + i + random.uniform(-2, 2) for i in range(100)]
        
        results = backtest.run(prices, initial_balance=10000)
        print(f"✅ 回测完成:")
        print(f"   最终资金: ${results['final_balance']:.2f}")
        print(f"   总收益率: {results['total_return']:.2f}%")
        print(f"   交易次数: {results['total_trades']}")
        
        return True
    except Exception as e:
        print(f"❌ 回测失败: {e}")
        return False

if __name__ == "__main__":
    print("🔧 AI量化交易项目完整修复测试")
    print("=" * 50)
    
    # 执行测试序列
    tests = [
        ("基础配置导入", test_basic_import),
        ("开仓过滤器修复", test_entry_filters_import),
        ("AI策略测试", test_ai_strategy),
        ("简单回测验证", run_simple_backtest)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n🧪 执行测试: {test_name}")
        result = test_func()
        results.append((test_name, result))
    
    print("\n" + "=" * 50)
    print("📊 测试结果汇总:")
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"   {test_name}: {status}")
    
    success_count = sum(1 for _, result in results if result)
    print(f"\n🎯 总体结果: {success_count}/{len(results)} 项测试通过")
    
    if success_count == len(results):
        print("🚀 所有测试通过！项目可以正常运行")
    else:
        print("⚠️  部分测试失败，需要进一步修复")
