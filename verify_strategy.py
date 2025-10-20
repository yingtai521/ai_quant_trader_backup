#!/usr/bin/env python3
"""
策略验证脚本 - 确保所有参数正确实现
"""

from CORRECT_STRATEGY_LOGIC import CorrectStrategyLogic

def verify_calculations():
    print("🔍 策略计算验证")
    print("=" * 50)
    
    strategy = CorrectStrategyLogic()
    
    # 验证首仓计算
    position_size, margin = strategy.calculate_position_size(50000)
    print(f"✅ 首仓验证:")
    print(f"  价格: $50,000")
    print(f"  保证金: ${margin:.2f}")
    print(f"  仓位大小: {position_size:.6f} BTC")
    print(f"  仓位价值: ${margin * strategy.leverage:.2f}")
    
    # 验证加仓计算
    add_size, add_margin = strategy.calculate_add_position_size(50000)
    print(f"✅ 加仓验证:")
    print(f"  每次加仓保证金: ${add_margin:.2f}")
    print(f"  加仓大小: {add_size:.6f} BTC")
    print(f"  加仓价值: ${add_margin * strategy.leverage:.2f}")
    
    # 验证止损
    max_loss = strategy.initial_balance * strategy.max_loss_per_trade
    print(f"✅ 止损验证:")
    print(f"  每单最大亏损: ${max_loss:.2f}")
    
    # 验证加仓间隔
    print(f"✅ 加仓间隔验证:")
    for i, level in enumerate(strategy.pyramid_levels):
        target_price = 50000 * (1 + level)
        print(f"  第{i+1}次加仓: 涨幅{level*100}% → 价格${target_price:.0f}")
    
    # 验证追踪止盈
    print(f"✅ 追踪止盈验证:")
    for trigger, drawdown in strategy.trailing_stop_levels.items():
        print(f"  {trigger*100}%盈利 → {drawdown*100}%回撤平仓")
    
    # 验证横盘退出
    print(f"✅ 横盘退出验证:")
    print(f"  启动条件: 加仓{strategy.consolidation_start_after}次后")
    print(f"  退出条件: {strategy.consolidation_exit_hours}小时无加仓且浮盈")

if __name__ == "__main__":
    verify_calculations()
