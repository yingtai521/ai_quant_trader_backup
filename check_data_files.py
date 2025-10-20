"""
检查现有数据文件格式并修复
"""

import json
import glob
import os

print("🔍 检查数据文件格式")
print("=" * 50)

# 查找所有数据文件
data_files = glob.glob("market_data_*.json") + glob.glob("real_market_data_*.json")
print(f"📁 找到 {len(data_files)} 个数据文件:")

for file in data_files:
    print(f"  - {file}")

# 检查每个文件的格式
for file in data_files:
    print(f"\n📊 检查文件: {file}")
    try:
        with open(file, 'r') as f:
            data = json.load(f)
        
        print(f"  文件大小: {os.path.getsize(file)} 字节")
        
        if 'collected_data' in data:
            print(f"  数据结构: collected_data (包含 {len(data['collected_data'])} 个数据点)")
            if data['collected_data']:
                sample = data['collected_data'][0]
                print(f"  数据点示例: {list(sample.keys())}")
        elif 'metadata' in data:
            print(f"  数据结构: metadata (包含 {data['metadata'].get('total_data_points', '未知')} 个数据点)")
        else:
            print(f"  未知数据结构，键: {list(data.keys())}")
            
    except Exception as e:
        print(f"  ❌ 读取失败: {e}")

print("\n🎯 诊断完成")
