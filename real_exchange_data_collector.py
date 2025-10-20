import ccxt
import pandas as pd
import json
import time
from datetime import datetime, timedelta
import os

print("📊 真实交易所数据收集器")
print("=" * 50)

class RealDataCollector:
    def __init__(self):
        self.exchanges = {
            'binance': ccxt.binance(),
            'okx': ccxt.okx(),
            # 可以添加更多交易所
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
                
                # 计算开始时间
                since = exchange.parse8601((datetime.now() - timedelta(days=days)).isoformat())
                
                # 获取OHLCV数据
                ohlcv = exchange.fetch_ohlcv(symbol, timeframe, since)
                
                if ohlcv:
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
            print("❌ 所有交易所都获取数据失败，生成模拟数据...")
            return self.generate_realistic_data(days)
    
    def generate_realistic_data(self, days=365):
        """生成真实市场特征的模拟数据"""
        print("🎲 生成真实市场特征的模拟数据...")
        
        dates = pd.date_range(end=datetime.now(), periods=days, freq='D')
        data = []
        
        # 真实BTC价格特征
        base_price = 50000
        volatility = 0.02  # 日波动率2%
        trend = 0.0002     # 微小正向趋势
        
        price = base_price
        
        for date in dates:
            # 真实市场波动模型
            random_walk = np.random.normal(0, volatility)
            price_change = price * (trend + random_walk)
            price += price_change
            
            # 防止价格异常
            price = max(price, 1000)
            
            # 生成OHLC数据
            open_price = price
            high_price = price * (1 + abs(np.random.normal(0, volatility/2)))
            low_price = price * (1 - abs(np.random.normal(0, volatility/2)))
            close_price = price * (1 + np.random.normal(0, volatility/4))
            volume = np.random.uniform(1000, 10000)
            
            data.append({
                'timestamp': date.isoformat(),
                'open': round(open_price, 2),
                'high': round(high_price, 2),
                'low': round(low_price, 2),
                'close': round(close_price, 2),
                'volume': round(volume, 2),
                'exchange': 'simulated'
            })
        
        df = pd.DataFrame(data)
        
        # 保存数据
        filename = f"{self.data_directory}/BTC_USDT_1d_{days}days_simulated.json"
        data_dict = {
            "metadata": {
                "symbol": "BTC/USDT",
                "timeframe": "1d",
                "days": days,
                "data_points": len(df),
                "collection_time": datetime.now().isoformat(),
                "exchanges": ["simulated"],
                "data_quality": "realistic_simulation"
            },
            "data": df.to_dict('records')
        }
        
        with open(filename, 'w') as f:
            json.dump(data_dict, f, indent=2)
        
        print(f"💾 模拟数据已保存: {filename}")
        return df

    def collect_multiple_timeframes(self, symbol='BTC/USDT', days=365):
        """收集多个时间框架的数据"""
        timeframes = ['1d', '4h', '1h']
        
        for tf in timeframes:
            print(f"\n🕒 收集 {tf} 数据...")
            self.get_historical_data(symbol, tf, days)

if __name__ == "__main__":
    collector = RealDataCollector()
    
    # 收集1年日线数据
    data = collector.get_historical_data('BTC/USDT', '1d', 365)
    
    # 收集多时间框架数据
    collector.collect_multiple_timeframes('BTC/USDT', 365)
    
    print(f"\n✅ 数据收集完成!")
    print("📁 数据保存在: real_market_data/ 目录")
