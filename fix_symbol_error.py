# 读取文件
with open('accurate_backtest.py', 'r') as f:
    content = f.read()

# 查找创建 position 的代码
import re

# 查找 positions[symbol] = { 这样的模式
pattern = r"positions\[symbol\] = \{"
if pattern in content:
    # 找到所有创建 position 的地方
    lines = content.split('\n')
    for i, line in enumerate(lines):
        if "positions[symbol] = {" in line:
            # 在下一行插入 symbol 字段
            if i+1 < len(lines):
                # 检查是否已经有 symbol 字段
                if "'symbol':" not in lines[i+1] and '"symbol":' not in lines[i+1]:
                    # 插入 symbol 字段
                    lines.insert(i+1, f"                'symbol': symbol,")
                    print(f"✅ 在第 {i+1} 行插入 symbol 字段")
    
    content = '\n'.join(lines)
    
    # 保存修复
    with open('accurate_backtest.py', 'w') as f:
        f.write(content)
    print("✅ 已修复 position 字典中的 symbol 字段")
else:
    print("❌ 未找到 positions[symbol] 模式")
