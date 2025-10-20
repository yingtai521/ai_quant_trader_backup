"""
修复版数据加载器 - 兼容各种数据格式
"""

import json
import glob
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

class FixedDataLoader:
    def __init__(self):
        self.data_files = glob.glob("market_data_*.json") + glob.glob("real_market_data_*.json")
    
    def load_all_data(self):
        """加载所有可用数据"""
        print("📁 加载所有本地数据...")
        
        all_prices = []
        total_points = 0
        
        for file in self.data_files:
            try:
                with open(file, 'r') as f:
                    data = json.load(f)
                
                prices = self.extract_prices(data)
                all_prices.extend(prices)
                total_points += len(prices)
                print(f"✅ {file}: 提取了 {len(prices)} 个价格点")
                
            except Exception as e:
                print(f"❌ {file}: 读取失败 - {e}")
        
        if total_points == 0:
            print("❌ 没有找到有效数据，生成大量测试数据")
            return self.generate_large_test_data()
        
        print(f"📊 总共加载 {total_points} 个价格点")
        return all_prices
    
    def extract_prices(self, data):
        """从各种数据格式中提取价格"""
        prices = []
        
        # 格式1: collected_data 结构
        if 'collected_data' in data:
            for point in data['collected_data']:
                if 'market_data' in point and 'close' in point['market_data']:
                    prices.append(point['market_data']['close'])
                elif 'market_data' in point and 'price' in point['market_data']:
                    prices.append(point['market_data']['price'])
        
        # 格式2: 直接的价格数组
        elif 'prices' in data:
            prices = data['prices']
        
        # 格式3: metadata + collected_data
        elif 'metadata' in data and 'collected_data' in data:
            for point in data['collected_data']:
                if isinstance(point, dict) and 'close' in point:
                    prices.append(point['close'])
                elif isinstance(point, (int, float)):
                    prices.append(point)
        
        # 格式4: 简单的价格列表
        elif isinstance(data, list):
            for item in data:
                if isinstance(item, dict) and 'close' in item:
                    prices.append(item['close'])
                elif isinstance(item, (int, float)):
                    prices.append(item)
        
        return prices
    
    def generate_large_test_data(self, days=365, points_per_day=24):
        """生成大量真实市场特征的测试数据"""
        print(f"📊 生成 {days} 天测试数据 ({days * points_per_day} 个点)...")
        
        np.random.seed(42)
        
        # 真实BTC市场特征
        base_price = 50000
        prices = [base_price]
        
        for i in range(days * points_per_day - 1):
            # 真实市场行为：趋势 + 波动 + 随机事件
            trend = 0.0002  # 轻微上涨趋势
            volatility = np.random.normal(0, 0.012)  # 1.2%日波动率
            
            # 随机市场事件（大涨大跌）
            if i % 100 == 0:
                event_impact = np.random.choice([-0.05, -0.02, 0.02, 0.05])
                volatility += event_impact
            
            # 均值回归效应
            mean_reversion = (base_price - prices[-1]) * 0.0001
            
            price_change = trend + volatility + mean_reversion
            new_price = prices[-1] * (1 + price_change)
            
            # 防止价格异常
            if new_price < 1000:
                new_price = prices[-1] * 1.02
            if new_price > 200000:
                new_price = prices[-1] * 0.98
                
            prices.append(new_price)
        
        print(f"✅ 生成 {len(prices)} 个价格点")
        return prices
    
    def save_test_data(self, prices, filename="large_test_data.json"):
        """保存测试数据"""
        data = {
            'metadata': {
                'generated_at': datetime.now().isoformat(),
                'data_points': len(prices),
                'price_range': f"${min(prices):.2f} - ${max(prices):.2f}",
                'data_type': 'generated_test_data'
            },
            'prices': prices
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"💾 测试数据已保存到: {filename}")
        return filename

def test_data_loader():
    """测试数据加载器"""
    print("🧪 测试数据加载器...")
    loader = FixedDataLoader()
    
    # 加载数据
    prices = loader.load_all_data()
    
    if len(prices) > 0:
        print(f"✅ 成功加载 {len(prices)} 个价格点")
        print(f"📈 价格范围: ${min(prices):.2f} - ${max(prices):.2f}")
        print(f"📊 平均价格: ${np.mean(prices):.2f}")
        print(f"📉 价格波动: {np.std(prices)/np.mean(prices)*100:.2f}%")
        
        # 保存测试数据
        loader.save_test_data(prices)
        
        return prices
    else:
        print("❌ 数据加载失败")
        return None

if __name__ == "__main__":
    prices = test_data_loader()
    
    if prices:
        print(f"\n🎯 现在有 {len(prices)} 个数据点可用于回测!")
        print("💡 下一步: 运行优化器")
    else:
        print("\n❌ 需要手动生成测试数据")
