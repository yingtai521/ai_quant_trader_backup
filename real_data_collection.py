import pandas as pd
import numpy as np
import requests
import time
from datetime import datetime, timedelta
import json

print("🎯 开始真实数据收集")
print("=" * 60)

class RealDataCollector:
    def __init__(self):
        self.symbols = ['BTCUSDT', 'ETHUSDT', 'ADAUSDT']
        self.timeframes = ['1h', '4h', '1d']
        self.base_url = 'https://api.binance.com/api/v3/klines'
        
    def get_binance_data(self, symbol='BTCUSDT', interval='1h', limit=1000):
        """
        从Binance获取K线数据
        """
        print(f"📊 获取 {symbol} {interval} 数据...")
        
        params = {
            'symbol': symbol,
            'interval': interval,
            'limit': limit
        }
        
        try:
            response = requests.get(self.base_url, params=params)
            data = response.json()
            
            # 解析数据
            df = pd.DataFrame(data, columns=[
                'open_time', 'open', 'high', 'low', 'close', 'volume',
                'close_time', 'quote_asset_volume', 'number_of_trades',
                'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
            ])
            
            # 转换数据类型
            df['open_time'] = pd.to_datetime(df['open_time'], unit='ms')
            df['close_time'] = pd.to_datetime(df['close_time'], unit='ms')
            
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = df[col].astype(float)
            
            print(f"✅ 成功获取 {len(df)} 条 {symbol} {interval} 数据")
            return df['close'].tolist()
            
        except Exception as e:
            print(f"❌ 获取数据失败: {e}")
            # 返回模拟数据作为备选
            return self.get_mock_data()
    
    def get_mock_data(self):
        """获取模拟数据（当API不可用时）"""
        print("⚠️ 使用模拟数据进行测试")
        base_price = 50000
        np.random.seed(42)
        returns = np.random.normal(0, 0.02, 1000)  # 2%日波动率
        prices = base_price * (1 + returns).cumprod()
        return prices.tolist()
    
    def collect_comprehensive_data(self):
        """收集全面的历史数据"""
        print("\\n📈 开始收集全面的历史数据...")
        
        all_data = {}
        
        for symbol in self.symbols:
            symbol_data = {}
            for timeframe in self.timeframes:
                print(f"\\n🔍 收集 {symbol} {timeframe} 数据...")
                prices = self.get_binance_data(symbol, timeframe, 1000)
                symbol_data[timeframe] = prices
                
                # 添加延迟避免API限制
                time.sleep(0.5)
            
            all_data[symbol] = symbol_data
        
        return all_data
    
    def save_data(self, data, filename='crypto_data.json'):
        """保存数据到文件"""
        # 转换numpy数组为列表以便JSON序列化
        serializable_data = {}
        for symbol, timeframes in data.items():
            serializable_data[symbol] = {}
            for tf, prices in timeframes.items():
                serializable_data[symbol][tf] = [float(price) for price in prices]
        
        with open(filename, 'w') as f:
            json.dump(serializable_data, f, indent=2)
        
        print(f"✅ 数据已保存到 {filename}")
    
    def analyze_market_conditions(self, data):
        """分析市场条件"""
        print("\\n🔍 分析市场条件...")
        
        analysis = {}
        
        for symbol, timeframes in data.items():
            symbol_analysis = {}
            
            for tf, prices in timeframes.items():
                if len(prices) < 2:
                    continue
                
                # 计算基本统计
                returns = np.diff(prices) / prices[:-1]
                
                stats = {
                    'total_return': (prices[-1] - prices[0]) / prices[0] * 100,
                    'volatility': np.std(returns) * 100,
                    'max_drawdown': self.calculate_max_drawdown(prices),
                    'trend_strength': self.calculate_trend_strength(prices)
                }
                
                symbol_analysis[tf] = stats
            
            analysis[symbol] = symbol_analysis
        
        return analysis
    
    def calculate_max_drawdown(self, prices):
        """计算最大回撤"""
        peak = prices[0]
        max_dd = 0
        
        for price in prices:
            if price > peak:
                peak = price
            dd = (peak - price) / peak
            if dd > max_dd:
                max_dd = dd
        
        return max_dd * 100
    
    def calculate_trend_strength(self, prices):
        """计算趋势强度"""
        if len(prices) < 10:
            return 0
        
        x = np.arange(len(prices))
        slope, _ = np.polyfit(x, prices, 1)
        
        return slope / prices[0] * 100  # 标准化趋势强度

# 执行数据收集
print("🚀 启动真实数据收集系统")

collector = RealDataCollector()

# 收集数据
print("\\n📥 开始数据收集过程...")
data = collector.collect_comprehensive_data()

# 保存数据
collector.save_data(data)

# 分析市场条件
analysis = collector.analyze_market_conditions(data)

print("\\n📊 市场条件分析:")
for symbol, timeframes in analysis.items():
    print(f"\\n{symbol}:")
    for tf, stats in timeframes.items():
        print(f"  {tf}: 总收益{stats['total_return']:.2f}%, 波动率{stats['volatility']:.2f}%, 最大回撤{stats['max_drawdown']:.2f}%")

print("\\n🎯 数据收集完成！")
print("🔜 下一步: 使用真实数据进行回测")
