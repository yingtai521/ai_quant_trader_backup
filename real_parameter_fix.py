"""
实际参数修复 - 真正替换硬编码为配置参数
"""

import os
import re

class RealParameterFixer:
    def __init__(self):
        self.config_params = {
            '10000': 'config.INITIAL_CAPITAL',
            '0.005': 'config.FIRST_POSITION_RATIO', 
            '0.4': 'config.ADD_POSITION_RATIO',
            '0.01': 'config.MAX_LOSS_PER_TRADE',
            '100': 'config.LEVERAGE'
        }
    
    def fix_accurate_backtest(self):
        """修复 accurate_backtest.py"""
        print("🔧 修复 accurate_backtest.py...")
        
        if not os.path.exists('accurate_backtest.py'):
            print("❌ 文件不存在")
            return False
        
        with open('accurate_backtest.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 修复具体的硬编码
        fixes = [
            # 修复初始资金
            (r'self\.initial_balance\s*=\s*10000', 'self.initial_balance = config.INITIAL_CAPITAL'),
            # 修复首仓比例
            (r'position_size\s*=\s*self\.initial_balance\s*\*\s*0\.005', 'position_size = self.initial_balance * config.FIRST_POSITION_RATIO'),
            # 修复加仓比例
            (r'scaling_amount\s*=\s*position\[\'size\'\]\s*\*\s*0\.4', 'scaling_amount = position[\'size\'] * config.ADD_POSITION_RATIO'),
            # 修复止损计算
            (r'self\.max_loss_per_trade\s*=\s*0\.01', 'self.max_loss_per_trade = config.MAX_LOSS_PER_TRADE'),
        ]
        
        fixed_count = 0
        for pattern, replacement in fixes:
            if re.search(pattern, content):
                content = re.sub(pattern, replacement, content)
                fixed_count += 1
                print(f"✅ 修复: {pattern} -> {replacement}")
        
        # 保存修复后的文件
        with open('accurate_backtest.py', 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✅ 完成 {fixed_count} 处修复")
        return fixed_count > 0
    
    def fix_comprehensive_validation(self):
        """修复 comprehensive_strategy_validation.py"""
        print("🔧 修复 comprehensive_strategy_validation.py...")
        
        if not os.path.exists('comprehensive_strategy_validation.py'):
            print("❌ 文件不存在")
            return False
        
        with open('comprehensive_strategy_validation.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 修复具体的硬编码
        fixes = [
            # 修复初始资金
            (r'self\.initial_capital\s*=\s*10000', 'self.initial_capital = config.INITIAL_CAPITAL'),
            # 修复杠杆
            (r'self\.leverage\s*=\s*100', 'self.leverage = config.LEVERAGE'),
            # 修复首仓比例
            (r'self\.first_position_ratio\s*=\s*0\.005', 'self.first_position_ratio = config.FIRST_POSITION_RATIO'),
            # 修复加仓比例
            (r'self\.add_position_ratio\s*=\s*0\.4', 'self.add_position_ratio = config.ADD_POSITION_RATIO'),
            # 修复止损比例
            (r'self\.max_loss_per_trade\s*=\s*0\.01', 'self.max_loss_per_trade = config.MAX_LOSS_PER_TRADE'),
        ]
        
        fixed_count = 0
        for pattern, replacement in fixes:
            if re.search(pattern, content):
                content = re.sub(pattern, replacement, content)
                fixed_count += 1
                print(f"✅ 修复: {pattern} -> {replacement}")
        
        # 保存修复后的文件
        with open('comprehensive_strategy_validation.py', 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✅ 完成 {fixed_count} 处修复")
        return fixed_count > 0
    
    def run_complete_fix(self):
        """运行完整修复"""
        print("🚀 开始实际参数修复...")
        print("="*50)
        
        success1 = self.fix_accurate_backtest()
        success2 = self.fix_comprehensive_validation()
        
        print(f"\n🎯 修复结果:")
        print(f"accurate_backtest.py: {'✅ 成功' if success1 else '❌ 失败'}")
        print(f"comprehensive_strategy_validation.py: {'✅ 成功' if success2 else '❌ 失败'}")
        
        if success1 or success2:
            print("\n💡 建议运行验证检查:")
            print("python3 deep_parameter_check.py")
        else:
            print("\n⚠️  未发现需要修复的问题")

if __name__ == "__main__":
    fixer = RealParameterFixer()
    fixer.run_complete_fix()
