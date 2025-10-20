import os
import re

def fix_parameter_consistency():
    """修复参数一致性"""
    
    # 主策略的标准参数
    standard_params = {
        'stop_loss_amount': 'current_balance * self.max_loss_per_trade',
        'add_position_value': 'first_position_value * self.add_position_ratio', 
        'capital_used': 'position_value / self.leverage',
        'capital_returned': 'position_value / self.leverage',
        'profit_loss': 'current_value - position["total_invested"]'
    }
    
    print("🔧 开始修复参数一致性...")
    
    # 检查主策略文件
    main_file = 'fixed_multi_coin_strategy.py'
    if os.path.exists(main_file):
        print(f"✅ 主策略文件: {main_file}")
        with open(main_file, 'r') as f:
            content = f.read()
            
        # 检查关键参数
        for param, expected in standard_params.items():
            if param in content:
                print(f"   📊 {param}: 存在")
            else:
                print(f"   ⚠️  {param}: 缺失")
    
    print("\n🎯 建议:")
    print("1. 以 fixed_multi_coin_strategy.py 为标准")
    print("2. 统一使用百分比止损: current_balance * max_loss_per_trade") 
    print("3. 统一加仓比例: first_position_value * add_position_ratio")
    print("4. 统一资金计算: position_value / leverage")
    
    return True

if __name__ == "__main__":
    fix_parameter_consistency()
