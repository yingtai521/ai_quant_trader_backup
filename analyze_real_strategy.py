import sys
import os
sys.path.append(os.path.dirname(__file__))

print("🔍 分析您真实的AI策略结构...")
print("=" * 50)

try:
    from ai_strategy import AIStrategy
    from entry_filters import EntryFilters
    
    # 创建模拟交易引擎
    class MockTradeEngine:
        def __init__(self):
            self.positions = []
            self.balance = 10000
            
    mock_engine = MockTradeEngine()
    
    # 实例化您的策略
    real_strategy = AIStrategy(mock_engine)
    real_filters = EntryFilters()
    
    print("✅ 成功加载您的策略")
    print(f"📋 AIStrategy 类的方法:")
    for method_name in dir(real_strategy):
        if not method_name.startswith("__"):
            print(f"   - {method_name}")
    
    print(f"📋 EntryFilters 类的方法:")
    for method_name in dir(real_filters):
        if not method_name.startswith("__"):
            print(f"   - {method_name}")
            
    # 尝试调用可能的方法
    print(f"\n🎯 测试策略方法:")
    try:
        if hasattr(real_strategy, 'make_decision'):
            result = real_strategy.make_decision()
            print(f"   make_decision(): {result}")
    except Exception as e:
        print(f"   make_decision() 错误: {e}")
        
    try:
        if hasattr(real_strategy, 'get_signal'):
            result = real_strategy.get_signal()
            print(f"   get_signal(): {result}")
    except Exception as e:
        print(f"   get_signal() 错误: {e}")
        
    try:
        if hasattr(real_filters, 'check_all_filters'):
            result = real_filters.check_all_filters({}, 50000)
            print(f"   check_all_filters(): {result}")
    except Exception as e:
        print(f"   check_all_filters() 错误: {e}")
        
except Exception as e:
    print(f"❌ 分析失败: {e}")
    print("�� 请检查 ai_strategy.py 和 entry_filters.py 文件是否存在且语法正确")

print(f"\n📁 当前目录文件:")
for file in os.listdir('.'):
    if file.endswith('.py') and ('strategy' in file.lower() or 'ai' in file.lower()):
        print(f"   - {file}")
