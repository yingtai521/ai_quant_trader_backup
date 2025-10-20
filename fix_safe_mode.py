# 读取配置文件
with open('config.py', 'r') as f:
    lines = f.readlines()

# 修改SAFE_MODE为True
new_lines = []
for line in lines:
    if "'SAFE_MODE': False" in line:
        new_lines.append("    'SAFE_MODE': True,  # 安全模式，不实际连接交易所\n")
    else:
        new_lines.append(line)

# 写回文件
with open('config.py', 'w') as f:
    f.writelines(new_lines)

print("✅ 已成功启用安全模式！")
