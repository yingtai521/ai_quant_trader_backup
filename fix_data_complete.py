import json
import os

def fix_all_data_files():
    """修复所有数据文件格式"""
    print("🔧 开始修复数据文件格式...")
    
    # 找到所有数据文件
    data_files = [f for f in os.listdir() if f.startswith('market_data') and f.endswith('.json')]
    
    if not data_files:
        print("❌ 没有找到数据文件")
        return
    
    for file in data_files:
        print(f"\n📁 处理文件: {file}")
        try:
            with open(file, 'r') as f:
                data = json.load(f)
            
            # 检查并修复格式
            if isinstance(data, list):
                print("  🔄 检测到列表格式，转换为标准格式...")
                new_data = {
                    "metadata": {
                        "total_data_points": len(data),
                        "collection_time": "2025-10-12 15:50:19",
                        "symbol": "BTCUSDT",
                        "interval": "1m"
                    },
                    "collected_data": data
                }
                
                # 备份原文件
                backup_file = file.replace('.json', '_backup.json')
                os.rename(file, backup_file)
                print(f"  💾 原文件已备份为: {backup_file}")
                
                # 保存修复后的文件
                with open(file, 'w') as f:
                    json.dump(new_data, f, indent=2)
                print(f"  ✅ 文件格式修复完成")
                
            elif isinstance(data, dict) and 'collected_data' in data:
                print("  ✅ 已经是标准格式，无需修复")
            else:
                print(f"  ⚠️ 未知格式，键: {list(data.keys())}")
                
        except Exception as e:
            print(f"  ❌ 处理失败: {e}")
    
    print(f"\n🎯 数据修复完成! 共处理 {len(data_files)} 个文件")

if __name__ == "__main__":
    fix_all_data_files()
