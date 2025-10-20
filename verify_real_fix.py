"""
验证实际修复效果
"""

import os
import re

def verify_fixes():
    print("🔍 验证实际修复效果")
    print("="*50)
    
    # 检查 accurate_backtest.py
    print("\n📄 accurate_backtest.py 修复验证:")
    if os.path.exists('accurate_backtest.py'):
        with open('accurate_backtest.py', 'r') as f:
            content = f.read()
        
        # 检查关键修复
        checks = [
            ('初始资金配置', 'self.initial_balance = config.INITIAL_CAPITAL'),
            ('首仓比例配置', 'position_size = self.initial_balance * config.FIRST_POSITION_RATIO'),
            ('配置导入', 'import unified_strategy_config')
        ]
        
        all_good = True
        for check_name, expected in checks:
            if expected in content:
                print(f"✅ {check_name}: 已修复")
            else:
                print(f"❌ {check_name}: 未修复")
                all_good = False
        
        # 检查硬编码残留
        hardcoded = re.findall(r'=\s*(10000|0\.005|0\.4|0\.01|100)\b', content)
        if hardcoded:
            print(f"🚨 发现硬编码残留: {hardcoded}")
            all_good = False
        else:
            print("✅ 无硬编码残留")
    
    # 检查 comprehensive_strategy_validation.py
    print("\n📄 comprehensive_strategy_validation.py 修复验证:")
    if os.path.exists('comprehensive_strategy_validation.py'):
        with open('comprehensive_strategy_validation.py', 'r') as f:
            content = f.read()
        
        checks = [
            ('初始资金配置', 'self.initial_capital = config.INITIAL_CAPITAL'),
            ('杠杆配置', 'self.leverage = config.LEVERAGE'),
            ('首仓比例配置', 'self.first_position_ratio = config.FIRST_POSITION_RATIO'),
            ('止损配置', 'self.max_loss_per_trade = config.MAX_LOSS_PER_TRADE'),
            ('配置导入', 'import unified_strategy_config')
        ]
        
        all_good = True
        for check_name, expected in checks:
            if expected in content:
                print(f"✅ {check_name}: 已修复")
            else:
                print(f"❌ {check_name}: 未修复")
                all_good = False
        
        hardcoded = re.findall(r'=\s*(10000|0\.005|0\.4|0\.01|100)\b', content)
        if hardcoded:
            print(f"🚨 发现硬编码残留: {hardcoded}")
            all_good = False
        else:
            print("✅ 无硬编码残留")
    
    print(f"\n🎯 总体验证结果: {'✅ 所有修复已生效' if all_good else '❌ 仍有问题需要修复'}")

if __name__ == "__main__":
    verify_fixes()
