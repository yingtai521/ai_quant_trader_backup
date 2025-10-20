"""
修复AI策略和交易引擎的配置导入问题
"""

def fix_ai_strategy_imports():
    """修复ai_strategy.py中的配置导入"""
    try:
        with open('ai_strategy.py', 'r') as f:
            content = f.read()
        
        # 检查是否有直接导入SIDEWAYS_EXIT_CONFIG
        if 'from config import SIDEWAYS_EXIT_CONFIG' in content:
            print("🔧 修复ai_strategy.py中的配置导入...")
            
            # 替换直接导入为通过config实例访问
            fixed_content = content.replace(
                'from config import SIDEWAYS_EXIT_CONFIG, RISK_CONFIG', 
                '# 配置通过config实例访问'
            )
            
            # 备份并保存
            import os
            if os.path.exists('ai_strategy.py.backup'):
                os.remove('ai_strategy.py.backup')
            os.rename('ai_strategy.py', 'ai_strategy.py.backup')
            
            with open('ai_strategy.py', 'w') as f:
                f.write(fixed_content)
            
            print("✅ ai_strategy.py导入已修复")
            return True
        else:
            print("✅ ai_strategy.py无需修复")
            return True
            
    except Exception as e:
        print(f"❌ 修复ai_strategy.py失败: {e}")
        return False

def fix_trade_engine_imports():
    """修复trade_engine.py中的配置导入"""
    try:
        with open('trade_engine.py', 'r') as f:
            content = f.read()
        
        # 检查是否有直接导入RISK_CONFIG
        if 'from config import RISK_CONFIG' in content:
            print("🔧 修复trade_engine.py中的配置导入...")
            
            # 替换直接导入为通过config实例访问
            fixed_content = content.replace(
                'from config import RISK_CONFIG', 
                '# 配置通过config实例访问'
            )
            
            # 备份并保存
            import os
            if os.path.exists('trade_engine.py.backup'):
                os.remove('trade_engine.py.backup')
            os.rename('trade_engine.py', 'trade_engine.py.backup')
            
            with open('trade_engine.py', 'w') as f:
                f.write(fixed_content)
            
            print("✅ trade_engine.py导入已修复")
            return True
        else:
            print("✅ trade_engine.py无需修复")
            return True
            
    except Exception as e:
        print(f"❌ 修复trade_engine.py失败: {e}")
        return False

def create_backtest_alias():
    """在backtest.py中添加Backtest别名"""
    try:
        with open('backtest.py', 'r') as f:
            content = f.read()
        
        # 检查是否已有Backtest别名
        if 'class Backtest' in content:
            print("✅ backtest.py中已有Backtest类")
            return True
        
        # 在文件末尾添加Backtest作为BacktestEngine的别名
        new_content = content.strip() + '\n\n# 添加Backtest别名以保持兼容性\nBacktest = BacktestEngine\n'
        
        # 备份并保存
        import os
        if os.path.exists('backtest.py.backup4'):
            os.remove('backtest.py.backup4')
        os.rename('backtest.py', 'backtest.py.backup4')
        
        with open('backtest.py', 'w') as f:
            f.write(new_content)
        
        print("✅ 已添加Backtest别名到backtest.py")
        return True
        
    except Exception as e:
        print(f"❌ 修复backtest.py失败: {e}")
        return False

def test_fixes():
    """测试所有修复"""
    print("\n🧪 测试修复结果...")
    
    tests_passed = 0
    total_tests = 3
    
    # 测试1: 检查Backtest导入
    try:
        from backtest import Backtest
        print("✅ Backtest导入成功")
        tests_passed += 1
    except Exception as e:
        print(f"❌ Backtest导入失败: {e}")
    
    # 测试2: 检查AI策略
    try:
        from ai_strategy import AIStrategy
        from config import Config
        config = Config()
        strategy = AIStrategy(config)
        print("✅ AI策略导入成功")
        tests_passed += 1
    except Exception as e:
        print(f"❌ AI策略导入失败: {e}")
    
    # 测试3: 检查交易引擎
    try:
        from trade_engine import TradeEngine
        from config import Config
        config = Config()
        engine = TradeEngine(config)
        print("✅ 交易引擎导入成功")
        tests_passed += 1
    except Exception as e:
        print(f"❌ 交易引擎导入失败: {e}")
    
    print(f"\n📊 测试结果: {tests_passed}/{total_tests} 通过")
    return tests_passed == total_tests

if __name__ == "__main__":
    print("🔧 修复模块导入问题...")
    print("=" * 50)
    
    success = True
    success &= fix_ai_strategy_imports()
    success &= fix_trade_engine_imports()
    success &= create_backtest_alias()
    
    if success:
        print("\n" + "=" * 50)
        print("🚀 开始验证修复...")
        if test_fixes():
            print("\n🎉 所有修复成功完成！")
            print("💡 现在可以正常运行您的量化交易系统了")
        else:
            print("\n⚠️  部分修复未完全成功，需要进一步检查")
    else:
        print("\n❌ 修复过程中出现错误")
