# 读取文件
with open('accurate_backtest.py', 'r') as f:
    content = f.read()

# 查找创建 position 的代码并修复
import re

# 查找开仓位置
pattern = r"position = \{([^}]+)\}"
matches = re.findall(pattern, content)

if matches:
    print("找到 position 定义:")
    for match in matches:
        print(f"  {match}")

# 修复开仓代码 - 确保包含 symbol
old_open_position = '''position = {
    'entry_price': current_price,
    'size': position_size,
    'total_invested': position_value,
    'stop_loss_price': current_price * (1 - stop_loss_pct),
    'scaling_count': 0,
    'entry_time': current_time
}'''

new_open_position = '''position = {
    'symbol': symbol,
    'entry_price': current_price,
    'size': position_size,
    'total_invested': position_value,
    'stop_loss_price': current_price * (1 - stop_loss_pct),
    'scaling_count': 0,
    'entry_time': current_time
}'''

if old_open_position in content:
    content = content.replace(old_open_position, new_open_position)
    print("✅ 已修复 position 字典")
else:
    print("❌ 未找到标准 position 定义，需要手动查找")

# 保存修复
with open('accurate_backtest.py', 'w') as f:
    f.write(content)
