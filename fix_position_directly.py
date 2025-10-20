# 读取文件
with open('accurate_backtest.py', 'r') as f:
    lines = f.readlines()

# 查找并修复 positions[symbol] 的定义
for i, line in enumerate(lines):
    if "positions[symbol] = {" in line:
        # 找到开头的行
        start_index = i
        # 找到结束的行
        end_index = i
        brace_count = 0
        for j in range(i, min(i+20, len(lines))):
            if '{' in lines[j]:
                brace_count += lines[j].count('{')
            if '}' in lines[j]:
                brace_count -= lines[j].count('}')
            if brace_count == 0:
                end_index = j
                break
        
        # 在第一个大括号后插入 symbol 字段
        for k in range(i, end_index+1):
            if lines[k].strip().startswith("'entry_price':") or lines[k].strip().startswith('"entry_price":'):
                # 在这一行之前插入 symbol 字段
                lines.insert(k, '                "symbol": symbol,\n')
                print(f"✅ 在第 {k} 行插入 symbol 字段")
                break

# 保存修复
with open('accurate_backtest.py', 'w') as f:
    f.writelines(lines)
print("✅ 已修复 position 字典")
