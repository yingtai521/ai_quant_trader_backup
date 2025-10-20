import ccxt
import pandas as pd
import json
import time
import numpy as np
from datetime import datetime, timedelta
import os

print("📊 修复版真实交易所数据收集器")
print("=" * 50)

class FixedRealDataCollector:
    def __init__(self):
        self.exchanges = {
            'binance': ccxt.binance(),
            'okx': ccxt.okx(),
        }
        self.data_directory = "real_market_data"
        os.makedirs(self.data_directory, exist_ok=True)
    
    def get_historical_data(self, symbol='BTC/USDT', timeframe='1d', days=365):
        """获取历史数据"""
        print(f"📈 获取 {symbol} {timeframe} 数据，最近 {days} 天...")
        
        all_data = []
        
        for exchange_name, exchange in self.exchanges.items():
            try:
                print(f"  尝试从 {exchange_name} 获取数据...")
                
                # 设置超时
                exchange.timeout = 30000
                
                # 计算开始时间
                since = exchange.parse8601((datetime.now() - timedelta(days=days)).isoformat())
                
                # 获取OHLCV数据
                ohlcv = exchange.fetch_ohlcv(symbol, timeframe, since)
                
                if ohlcv and len(ohlcv) > 0:
                    df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
                    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
                    df['exchange'] = exchange_name
                    
                    all_data.append(df)
                    print(f"  ✅ {exchange_name}: 获取 {len(ohlcv)} 条数据")
                else:
                    print(f"  ❌ {exchange_name}: 无数据")
                    
            except Exception as e:
                print(f"  ❌ {exchange_name}: 获取失败 - {e}")
        
        if all_data:
            # 合并数据
            combined_df = pd.concat(all_data, ignore_index=True)
            combined_df = combined_df.sort_values('timestamp')
            
            # 保存数据
            filename = f"{self.data_directory}/{symbol.replace('/', '_')}_{timeframe}_{days}days.json"
            
            data_dict = {
                "metadata": {
                    "symbol": symbol,
                    "timeframe": timeframe,
                    "days": days,
                    "data_points": len(combined_df),
                    "collection_time": datetime.now().isoformat(),
                    "exchanges": list(set(combined_df['exchange']))
                },
                "data": combined_df.to_dict('records')
            }
            
            with open(filename, 'w') as f:
                json.dump(data_dict, f, indent=2)
            
            print(f"💾 数据已保存: {filename}")
            print(f"📊 总数据点: {len(combined_df)}")
            print(f"📅 时间范围: {combined_df['timestamp'].min()} 到 {combined_df['timestamp'].max()}")
            
            return combined_df
        else:
            print("❌ 所有交易所都获取数据失败，生成高质量模拟数据...")
            return self.generate_high_quality_simulation(days)
    
    def generate_high_quality_simulation(self, days=365):
        """生成高质量模拟数据 - 修复版"""
        print("🎲 生成高质量真实市场特征模拟数据...")
        
        dates = pd.date_range(end=datetime.now(), periods=days, freq='D')
        data = []
        
        # 真实BTC价格特征 - 基于历史波动
        base_price = 50000
        daily_volatility = 0.02  # 日波动率2%
        trend = 0.0002           # 微小正向趋势
        
        price = base_price
        
        for i, date in enumerate(dates):
            # 真实市场波动模型
            random_walk = np.random.normal(0, daily_volatility)
            
            # 添加市场周期效应
            cycle_effect = np.sin(i / 30) * 0.005  # 月度周期
            
            price_change = price * (trend + random_walk + cycle_effect)
            price += price_change
            
            # 防止价格异常
            price = max(price, 1000)
            price = min(price, 200000)
            
            # 生成真实的OHLC数据
            open_price = price
            daily_range = abs(np.random.normal(0, daily_volatility/2))
            high_price = price * (1 + daily_range)
            low_price = price * (1 - daily_range * 0.8)  # 通常高点比低点更极端
            close_price = price * (1 + np.random.normal(0, daily_volatility/4))
            
            # 确保价格合理性
            high_price = max(high_price, open_price, close_price, low_price)
            low_price = min(low_price, open_price, close_price, high_price)
            
            volume = np.random.lognormal(8, 1)  # 对数正态分布的成交量
            
            data.append({
                'timestamp': date.isoformat(),
                'open': round(open_price, 2),
                'high': round(high_price, 2),
                'low': round(low_price, 2),
                'close': round(close_price, 2),
                'volume': round(volume, 2),
                'exchange': 'high_quality_simulation'
            })
        
        df = pd.DataFrame(data)
        
        # 保存数据
        filename = f"{self.data_directory}/BTC_USDT_1d_{days}days_high_quality.json"
        data_dict = {
            "metadata": {
                "symbol": "BTC/USDT",
                "timeframe": "1d",
                "days": days,
                "data_points": len(df),
                "collection_time": datetime.now().isoformat(),
                "exchanges": ["high_quality_simulation"],
                "data_quality": "high_quality_simulation",
                "volatility": f"{daily_volatility:.1%}",
                "description": "基于真实市场特征的高质量模拟数据"
            },
            "data": df.to_dict('records')
        }
        
        with open(filename, 'w') as f:
            json.dump(data_dict, f, indent=2)
        
        print(f"💾 高质量模拟数据已保存: {filename}")
        print(f"📊 生成 {len(df)} 个数据点")
        print(f"📈 价格范围: ${df['low'].min():.2f} - ${df['high'].max():.2f}")
        print(f"🎲 模拟波动率: {daily_volatility:.1%}")
        
        return df

    def collect_multiple_symbols(self, days=365):
        """收集多个交易对数据"""
        symbols = ['BTC/USDT', 'ETH/USDT', 'ADA/USDT']
        timeframes = ['1d', '4h']
        
        for symbol in symbols:
            for tf in timeframes:
                print(f"\n🔄 收集 {symbol} {tf} 数据...")
                try:
                    self.get_historical_data(symbol, tf, days)
                    time.sleep(1)  # 避免请求过快
                except Exception as e:
                    print(f"❌ {symbol} {tf} 收集失败: {e}")

if __name__ == "__main__":
    collector = FixedRealDataCollector()
    
    print("🚀 开始大规模数据收集...")
    
    # 收集BTC 1年日线数据
    print("\n" + "="*50)
    data = collector.get_historical_data('BTC/USDT', '1d', 365)
    
    # 收集多个交易对数据
    print("\n" + "="*50)
    collector.collect_multiple_symbols(365)
    
    print(f"\n✅ 数据收集完成!")
    print("📁 所有数据保存在: real_market_data/ 目录")
