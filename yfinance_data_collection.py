import yfinance as yf
import pandas as pd
import numpy as np
import json
from datetime import datetime, timedelta
import completely_fixed_strategy_corrected as strategy

print("🎯 使用 yfinance 收集真实加密货币数据")
print("=" * 60)

class YFinanceDataCollector:
    def __init__(self):
        self.symbols = ['BTC-USD', 'ETH-USD', 'ADA-USD']
        self.timeframes = ['1h', '1d']  # yfinance 支持的时间框架
        
    def get_crypto_data(self, symbol='BTC-USD', period='2y', interval='1h'):
        """
        使用 yfinance 获取加密货币数据
        """
        print(f"📊 获取 {symbol} {interval} 数据 (周期: {period})...")
        
        try:
            # 下载数据
            ticker = yf.Ticker(symbol)
            data = ticker.history(period=period, interval=interval)
            
            if data.empty:
                print(f"❌ 未找到 {symbol} 的数据")
                return self.get_mock_data()
            
            print(f"✅ 成功获取 {len(data)} 条 {symbol} {interval} 数据")
            print(f"   时间范围: {data.index[0]} 到 {data.index[-1]}")
            print(f"   价格范围: ${data['Close'].min():.2f} - ${data['Close'].max():.2f}")
            
            return data['Close'].tolist()
            
        except Exception as e:
            print(f"❌ 获取数据失败: {e}")
            return self.get_mock_data()
    
    def get_mock_data(self):
        """获取模拟数据作为备选"""
        print("⚠️ 使用模拟数据进行测试")
        base_price = 50000
        np.random.seed(42)
        returns = np.random.normal(0, 0.015, 1000)  # 1.5%日波动率
        prices = base_price * (1 + returns).cumprod()
        return prices.tolist()
    
    def collect_comprehensive_data(self):
        """收集全面的历史数据"""
        print("\n📈 开始使用 yfinance 收集数据...")
        
        all_data = {}
        
        for symbol in self.symbols:
            symbol_data = {}
            for timeframe in self.timeframes:
                print(f"\n🔍 收集 {symbol} {timeframe} 数据...")
                
                # 根据时间框架调整周期
                period = '2y' if timeframe == '1h' else '5y'
                prices = self.get_crypto_data(symbol, period, timeframe)
                symbol_data[timeframe] = prices
                
                # 添加延迟避免请求限制
                import time
                time.sleep(1)
            
            all_data[symbol] = symbol_data
        
        return all_data
    
    def save_data(self, data, filename='crypto_data_yfinance.json'):
        """保存数据到文件"""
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
        print("\n🔍 分析市场条件...")
        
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
                    'trend_strength': self.calculate_trend_strength(prices),
                    'data_points': len(prices)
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
print("🚀 启动 yfinance 数据收集系统")

collector = YFinanceDataCollector()

# 收集数据
print("\n📥 开始数据收集过程...")
data = collector.collect_comprehensive_data()

# 保存数据
collector.save_data(data)

# 分析市场条件
analysis = collector.analyze_market_conditions(data)

print("\n�� 市场条件分析:")
for symbol, timeframes in analysis.items():
    print(f"\n{symbol}:")
    for tf, stats in timeframes.items():
        print(f"  {tf}:")
        print(f"    总收益: {stats['total_return']:.2f}%")
        print(f"    波动率: {stats['volatility']:.2f}%")
        print(f"    最大回撤: {stats['max_drawdown']:.2f}%")
        print(f"    趋势强度: {stats['trend_strength']:.4f}%")
        print(f"    数据点数: {stats['data_points']}")

print("\n🎯 数据收集完成！")
print("🔜 下一步: 使用真实数据进行回测")
