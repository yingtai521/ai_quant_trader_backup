import numpy as np

print("🔧 修复剩余错误")
print("=" * 50)

# 修复策略文件中的max()错误
with open('completely_fixed_strategy_corrected.py', 'r') as f:
    content = f.read()

# 修复max()空列表问题
content = content.replace(
    "print(f\"   最大加仓次数: {max([t.get('count', 0) for t in trades if t['action'] == 'PYRAMID'])}\")", 
    "pyramid_trades = [t.get('count', 0) for t in trades if t['action'] == 'PYRAMID']\n    max_pyramid = max(pyramid_trades) if pyramid_trades else 0\n    print(f\"   最大加仓次数: {max_pyramid}\")"
)

with open('completely_fixed_strategy_corrected.py', 'w') as f:
    f.write(content)

print("✅ 修复了策略文件中的max()错误")

# 修复路线图文件中的键名错误
with open('project_roadmap.py', 'r') as f:
    roadmap_content = f.read()

# 修复键名
roadmap_content = roadmap_content.replace("'task':", "'任务':")

with open('project_roadmap_corrected.py', 'w') as f:
    f.write(roadmap_content)

print("✅ 修复了路线图文件中的键名错误")

print("\n🎯 现在重新运行修复后的代码...")
