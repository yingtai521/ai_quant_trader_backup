"""
修复配置不一致问题
"""

# 读取当前config.py
with open('config.py', 'r') as f:
    content = f.read()

# 在TRADING_CONFIG中添加symbol字段
if "'symbol':" not in content:
    # 找到TRADING_CONFIG字典开始的位置
    start = content.find("TRADING_CONFIG = {")
    if start != -1:
        # 找到第一行配置项结束的位置
        line_end = content.find("\n", content.find("'INITIAL_POSITION':", start))
        if line_end != -1:
            # 插入symbol配置
            new_content = content[:line_end] + ",\n    'symbol': 'BTC/USDT'" + content[line_end:]
            
            # 写回文件
            with open('config.py', 'w') as f:
                f.write(new_content)
            print("✅ 已修复配置：在TRADING_CONFIG中添加了symbol字段")
        else:
            print("❌ 无法找到插入位置")
    else:
        print("❌ 无法找到TRADING_CONFIG")
else:
    print("✅ symbol字段已存在，无需修复")

print("修复完成！")
