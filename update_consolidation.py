# 读取配置文件
with open('unified_strategy_config.py', 'r') as f:
    content = f.read()

# 更新横盘退出参数
content = content.replace("CONSOLIDATION_LOW_VOL = 48", "CONSOLIDATION_LOW_VOL = 12")
content = content.replace("CONSOLIDATION_MEDIUM_VOL = 36", "CONSOLIDATION_MEDIUM_VOL = 6")  
content = content.replace("CONSOLIDATION_HIGH_VOL = 24", "CONSOLIDATION_HIGH_VOL = 3")

# 保存更新
with open('unified_strategy_config.py', 'w') as f:
    f.write(content)

print("✅ 横盘退出参数已更新为: 12/6/3小时")
