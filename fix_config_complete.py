# 读取当前config.py
with open('config.py', 'r') as f:
    content = f.read()

# 检查并添加缺失的配置项
missing_configs = []

# 检查 ADD_POSITION_CONFIG
if 'ADD_POSITION_CONFIG' not in content:
    missing_configs.append("""
# 加仓策略配置
ADD_POSITION_CONFIG = {
    'add_interval_percent': 0.2,
    'add_profit_ratio': 0.8,
    'max_add_count': 10,
    'stop_add_percent': 2.0,
}""")

# 检查 DYNAMIC_TAKE_PROFIT  
if 'DYNAMIC_TAKE_PROFIT' not in content:
    missing_configs.append("""
# 动态移动止盈配置
DYNAMIC_TAKE_PROFIT = {
    'level1_trigger': 3.0,
    'level1_drawdown': 20.0,
    'level2_trigger': 7.0,
    'level2_drawdown': 25.0,
}""")

# 检查 RISK_CONFIG
if 'RISK_CONFIG' not in content:
    missing_configs.append("""
# 风险控制配置
RISK_CONFIG = {
    'initial_position_percent': 0.5,
    'stop_loss_percent': 1.0,
    'daily_stop_loss_percent': 5.0,
    'max_position_count': 3,
}""")

# 添加缺失的配置
if missing_configs:
    # 找到最后一个配置项的结束位置
    last_config_end = content.rfind('}')
    if last_config_end != -1:
        # 在最后一个配置项后添加缺失的配置
        new_content = content[:last_config_end+1] + '\n'.join(missing_configs) + '\n'
        with open('config.py', 'w') as f:
            f.write(new_content)
        print("✅ 已添加缺失的配置项")
    else:
        print("❌ 无法找到配置文件结构")
else:
    print("✅ 所有配置项已存在")

# 验证修复
print("\n�� 验证配置...")
with open('config.py', 'r') as f:
    updated_content = f.read()
    
for config in ['ADD_POSITION_CONFIG', 'DYNAMIC_TAKE_PROFIT', 'RISK_CONFIG']:
    if config in updated_content:
        print(f"✅ {config} 配置存在")
    else:
        print(f"❌ {config} 配置缺失")
