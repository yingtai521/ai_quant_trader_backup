# 读取配置文件
with open('unified_strategy_config.py', 'r') as f:
    content = f.read()

# 更新注释
content = content.replace("# 低波动横盘时间: 48小时", "# 低波动横盘时间: 12小时")
content = content.replace("# 中波动横盘时间: 36小时", "# 中波动横盘时间: 6小时")  
content = content.replace("# 高波动横盘时间: 24小时", "# 高波动横盘时间: 3小时")

# 保存更新
with open('unified_strategy_config.py', 'w') as f:
    f.write(content)

print("✅ 配置文件注释已更新")
