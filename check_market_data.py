import json
import os

def check_market_data_files():
    """检查市场数据文件的实际格式"""
    real_market_dir = "real_market_data"
    
    if not os.path.exists(real_market_dir):
        print(f"❌ 目录不存在: {real_market_dir}")
        return
    
    print(f"📁 检查目录: {real_market_dir}")
    files = os.listdir(real_market_dir)
    print(f"找到 {len(files)} 个文件:")
    
    for file in files:
        if file.endswith('.json'):
            file_path = os.path.join(real_market_dir, file)
            print(f"\n📊 检查文件: {file}")
            print(f"   文件大小: {os.path.getsize(file_path)} 字节")
            
            try:
                with open(file_path, 'r') as f:
                    data = json.load(f)
                
                print(f"   数据类型: {type(data)}")
                
                if isinstance(data, list):
                    print(f"   列表长度: {len(data)}")
                    if len(data) > 0:
                        first_item = data[0]
                        print(f"   第一个元素类型: {type(first_item)}")
                        if isinstance(first_item, dict):
                            print(f"   第一个元素键: {list(first_item.keys())}")
                        else:
                            print(f"   第一个元素值: {first_item}")
                elif isinstance(data, dict):
                    print(f"   字典键: {list(data.keys())}")
                
            except Exception as e:
                print(f"   ❌ 加载失败: {e}")

if __name__ == "__main__":
    check_market_data_files()
