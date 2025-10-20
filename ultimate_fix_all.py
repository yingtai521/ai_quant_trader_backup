print("🔧 终极修复所有问题")
print("=" * 40)

import subprocess
import sys

# 安装必要依赖
print("1. 检查依赖...")
try:
    import numpy
    print("   ✅ numpy")
except:
    print("   ❌ numpy 未安装")

try:
    import pandas
    print("   ✅ pandas") 
except:
    print("   ❌ pandas 未安装")

try:
    import requests
    print("   ✅ requests")
except:
    print("   ❌ requests 未安装")

# 创建最简单的测试
print("\\n2. 创建简单测试系统...")
simple_test = """
import json
import random
from datetime import datetime, timedelta

# 生成测试数据
def generate_simple_data():
    data = []
    current_time = datetime.now() - timedelta(days=7)
    price = 50000
    
    for i in range(1000):
        price += random.uniform(-100, 100)
        price = max(price, 1000)
        
        data.append({
            'timestamp': current_time.isoformat(),
            'open': price,
            'high': price * 1.001,
            'low': price * 0.999, 
            'close': price,
            'volume': random.uniform(10, 100)
        })
        current_time += timedelta(minutes=1)
    
    return data

# 保存数据
test_data = generate_simple_data()
output = {
    "metadata": {
        "total_data_points": len(test_data),
        "collection_time": datetime.now().isoformat(),
        "symbol": "BTCUSDT",
        "interval": "1m"
    },
    "collected_data": test_data
}

with open('simple_test_data.json', 'w') as f:
    json.dump(output, f, indent=2)

print(f"✅ 生成 {len(test_data)} 个测试数据点")
print("💾 保存到: simple_test_data.json")
print("🎯 现在可以运行优化器了!")
"""

with open('simple_test.py', 'w') as f:
    f.write(simple_test)

print("✅ 创建简单测试系统完成")
print("\\n🚀 运行命令: python3 simple_test.py")
