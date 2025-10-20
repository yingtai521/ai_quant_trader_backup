import os
import json

print("🔍 项目状态检查")
print("=" * 40)

# 检查数据文件
print("📁 数据文件:")
data_files = [f for f in os.listdir() if f.endswith('.json') and 'data' in f.lower()]
for f in data_files:
    size = os.path.getsize(f)
    print(f"  {f} - {size} bytes")

# 检查结果文件
print("\n📊 结果文件:")
result_files = [f for f in os.listdir() if 'result' in f.lower() or 'optimization' in f.lower()]
for f in result_files:
    if os.path.exists(f):
        size = os.path.getsize(f)
        print(f"  {f} - {size} bytes")

# 检查优化器文件
print("\n🤖 优化器文件:")
optimizer_files = [f for f in os.listdir() if 'optimizer' in f.lower() and f.endswith('.py')]
for f in optimizer_files:
    size = os.path.getsize(f)
    print(f"  {f} - {size} bytes")

print(f"\n✅ 状态检查完成!")
print(f"📊 找到 {len(data_files)} 个数据文件")
print(f"📈 找到 {len(result_files)} 个结果文件") 
print(f"🔧 找到 {len(optimizer_files)} 个优化器")
