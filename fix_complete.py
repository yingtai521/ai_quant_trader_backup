"""
完全修复 TRADING_CONFIG 语法
"""

# 读取整个文件
with open('config.py', 'r') as f:
    content = f.read()

# 找到并修复 TRADING_CONFIG 部分
import re

# 匹配 TRADING_CONFIG 字典
pattern = r"TRADING_CONFIG = \{([^}]+)\}"
match = re.search(pattern, content)

if match:
    # 提取字典内容
    dict_content = match.group(1)
    
    # 修复内容：确保每行都有正确的逗号
    lines = dict_content.strip().split('\n')
    fixed_lines = []
    
    for i, line in enumerate(lines):
        line = line.strip()
        if line and not line.endswith(',') and i != len(lines) - 1:
            line += ','
        fixed_lines.append(line)
    
    # 重建 TRADING_CONFIG
    fixed_dict = "TRADING_CONFIG = {\n    " + "\n    ".join(fixed_lines) + "\n}"
    
    # 替换原内容
    new_content = content[:match.start()] + fixed_dict + content[match.end():]
    
    # 写回文件
    with open('config.py', 'w') as f:
        f.write(new_content)
    
    print("✅ TRADING_CONFIG 语法完全修复")
else:
    print("❌ 无法找到 TRADING_CONFIG")
