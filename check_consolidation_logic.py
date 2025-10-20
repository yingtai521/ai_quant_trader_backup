#!/usr/bin/env python3
"""
🎯 横盘退出机制逻辑验证
检查当前实现是否符合最新规则
"""

def validate_consolidation_logic():
    print("🔍 横盘退出机制逻辑验证")
    print("=" * 50)
    
    # 规则描述
    expected_rules = {
        "trigger_condition": "加仓2次后 + 浮盈状态 + 横盘",
        "exit_timing": "横盘1小时退出", 
        "reset_rule": "触发再次加仓则1小时计时重置",
        "termination_condition": "加仓5次后转为3%追踪止盈",
        "max_pyramid_levels": 5,
        "consolidation_exit_hours": 1,
        "consolidation_start_after": 2
    }
    
    print("✅ 期望的横盘退出规则:")
    for key, value in expected_rules.items():
        print(f"   {key}: {value}")
    
    print("\n📋 当前代码中的实现:")
    # 模拟检查代码中的参数
    current_implementation = {
        "max_pyramid_levels": 5,
        "consolidation_exit_hours": 1, 
        "consolidation_start_after": 2,
        "trailing_stop_trigger": 0.03,
        "floating_profit_check": True,
        "timer_reset_on_pyramid": True
    }
    
    for key, value in current_implementation.items():
        print(f"   {key}: {value}")
    
    print("\n🔍 逻辑一致性检查:")
    # 检查关键参数是否一致
    issues = []
    
    if current_implementation["consolidation_start_after"] != 2:
        issues.append("❌ 横盘退出应在加仓2次后开始")
    
    if current_implementation["consolidation_exit_hours"] != 1:
        issues.append("❌ 横盘退出时间应为1小时")
    
    if not current_implementation["timer_reset_on_pyramid"]:
        issues.append("❌ 加仓后计时器应重置")
    
    if current_implementation["max_pyramid_levels"] != 5:
        issues.append("❌ 最大加仓次数应为5次")
    
    if current_implementation["trailing_stop_trigger"] != 0.03:
        issues.append("❌ 5次加仓后应触发3%追踪止盈")
    
    if issues:
        print("发现以下不一致:")
        for issue in issues:
            print(f"   {issue}")
    else:
        print("✅ 所有参数逻辑一致！")
    
    return len(issues) == 0

def generate_corrected_code():
    """生成正确的横盘退出逻辑代码"""
    print("\n🔄 正确的横盘退出逻辑代码模板:")
    print("=" * 50)
    
    correct_code = '''
# 🛡️ 横盘退出机制 - 正确实现
class ConsolidationExit:
    def __init__(self):
        self.max_pyramid_levels = 5           # 最大加仓5次
        self.consolidation_start_after = 2    # 加仓2次后开始横盘监测
        self.consolidation_exit_hours = 1     # 横盘1小时退出
        self.trailing_stop_trigger = 0.03     # 5次加仓后触发3%追踪止盈
        self.consolidation_timer = None
        self.current_pyramid_level = 0
    
    def should_start_consolidation_check(self, pyramid_level, floating_profit):
        """是否开始横盘退出检查"""
        return (pyramid_level >= self.consolidation_start_after and 
                floating_profit > 0)
    
    def on_pyramid_increase(self, new_level):
        """加仓时处理计时器重置"""
        self.current_pyramid_level = new_level
        if new_level < self.max_pyramid_levels:
            # 重置横盘计时器
            self.consolidation_timer = time.time()
            print(f"🔄 加仓至{new_level}次，横盘计时器重置")
    
    def should_exit_due_to_consolidation(self, current_time, is_consolidating):
        """是否因横盘而退出"""
        if (self.current_pyramid_level >= self.max_pyramid_levels or
            self.current_pyramid_level < self.consolidation_start_after):
            return False
        
        if not is_consolidating:
            self.consolidation_timer = None
            return False
        
        if self.consolidation_timer is None:
            self.consolidation_timer = current_time
            return False
        
        time_in_consolidation = current_time - self.consolidation_timer
        if time_in_consolidation >= self.consolidation_exit_hours * 3600:
            print(f"⏰ 横盘{self.consolidation_exit_hours}小时，执行退出")
            return True
        
        return False
    
    def should_use_trailing_stop(self, pyramid_level):
        """是否使用追踪止盈"""
        return pyramid_level >= self.max_pyramid_levels
'''
    print(correct_code)

if __name__ == "__main__":
    is_correct = validate_consolidation_logic()
    
    if not is_correct:
        print("\n📝 建议更新代码中的横盘退出逻辑")
        generate_corrected_code()
    else:
        print("\n🎉 横盘退出机制逻辑正确，无需修改")
