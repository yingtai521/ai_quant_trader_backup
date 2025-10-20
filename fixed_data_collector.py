import json
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import os

print("📊 修复版数据收集器 - 完整导入")
print("=" * 50)

class FixedDataCollector:
    def __init__(self):
        self.data_directory = "real_market_data"
        os.makedirs(self.data_directory, exist_ok=True)
    
    def generate_high_quality_data(self, symbol='BTC/USDT', days=365):
        """生成高质量市场数据"""
        print(f"🎲 生成 {symbol} {days}天高质量数据...")
        
        dates = pd.date_range(end=datetime.now(), periods=days, freq='D')
        data = []
        
        # 真实市场参数
        base_price = 50000
        daily_volatility = 0.025  # 2.5%日波动率
        trend = 0.0003            # 微小正向趋势
        
        price = base_price
        
        for i, date in enumerate(dates):
            # 复杂市场模型
            random_walk = np.random.normal(0, daily_volatility)
            
            # 市场周期效应
            cycle_effect = np.sin(i / 30) * 0.008  # 月度周期
            
            # 跳跃风险 (黑天鹅事件)
            jump_risk = 0
            if np.random.random() < 0.003:  # 0.3%概率发生跳跃
                jump_risk = np.random.normal(0, 0.08)  # 8%的跳跃
            
            price_change = price * (trend + random_walk + cycle_effect + jump_risk)
            price += price_change
            
            # 价格边界控制
            price = max(price, 10000)
            price = min(price, 150000)
            
            # 生成真实的OHLC数据
            open_price = price
            daily_range = abs(np.random.normal(0, daily_volatility/2))
            high_price = price * (1 + daily_range * 1.2)   # 高点更极端
            low_price = price * (1 - daily_range)          # 低点相对温和
            close_price = price * (1 + np.random.normal(0, daily_volatility/3))
            
            # 确保价格合理性
            high_price = max(high_price, open_price, close_price, low_price)
            low_price = min(low_price, open_price, close_price, high_price)
            
            # 成交量 - 对数正态分布
            volume = np.random.lognormal(9, 1.2)
            
            data.append({
                'timestamp': date.isoformat(),
                'open': round(open_price, 2),
                'high': round(high_price, 2),
                'low': round(low_price, 2),
                'close': round(close_price, 2),
                'volume': round(volume, 2),
                'symbol': symbol
            })
        
        df = pd.DataFrame(data)
        
        # 保存数据
        filename = f"{self.data_directory}/{symbol.replace('/', '_')}_1d_{days}days_high_quality.json"
        output = {
            "metadata": {
                "symbol": symbol,
                "timeframe": "1d",
                "days": days,
                "data_points": len(df),
                "collection_time": datetime.now().isoformat(),
                "data_quality": "high_quality_simulation",
                "volatility": f"{daily_volatility:.1%}",
                "description": "基于真实市场特征的高质量模拟数据"
            },
            "data": df.to_dict('records')
        }
        
        with open(filename, 'w') as f:
            json.dump(output, f, indent=2)
        
        print(f"💾 高质量数据已保存: {filename}")
        print(f"📊 生成 {len(df)} 个数据点")
        print(f"📈 价格范围: ${df['low'].min():.2f} - ${df['high'].max():.2f}")
        print(f"🎲 模拟波动率: {daily_volatility:.1%}")
        
        return df

    def generate_multiple_market_conditions(self):
        """生成多种市场条件的数据"""
        print("🔄 生成多种市场条件数据...")
        
        market_conditions = {
            'bull_market': {'base_price': 50000, 'trend': 0.0008, 'volatility': 0.02},
            'bear_market': {'base_price': 50000, 'trend': -0.0006, 'volatility': 0.03},
            'high_volatility': {'base_price': 50000, 'trend': 0.0002, 'volatility': 0.05},
            'low_volatility': {'base_price': 50000, 'trend': 0.0001, 'volatility': 0.01}
        }
        
        for condition, params in market_conditions.items():
            print(f"\n📊 生成 {condition} 数据...")
            self.generate_market_condition_data(condition, params)
    
    def generate_market_condition_data(self, condition, params, days=365):
        """生成特定市场条件数据"""
        dates = pd.date_range(end=datetime.now(), periods=days, freq='D')
        data = []
        
        price = params['base_price']
        
        for i, date in enumerate(dates):
            # 市场特定模型
            random_walk = np.random.normal(0, params['volatility'])
            
            # 条件特定效应
            if condition == 'bull_market':
                cycle_effect = np.sin(i / 25) * 0.005  # 强势周期
            elif condition == 'bear_market':
                cycle_effect = np.sin(i / 60) * -0.008  # 弱势周期
            else:
                cycle_effect = np.sin(i / 45) * 0.003   # 正常周期
            
            price_change = price * (params['trend'] + random_walk + cycle_effect)
            price += price_change
            
            # 价格边界
            price = max(price, 10000)
            
            # 生成OHLC
            open_price = price
            high_price = price * (1 + abs(np.random.normal(0, params['volatility']/2)))
            low_price = price * (1 - abs(np.random.normal(0, params['volatility']/2)))
            close_price = price * (1 + np.random.normal(0, params['volatility']/4))
            
            volume = np.random.lognormal(8, 1)
            
            data.append({
                'timestamp': date.isoformat(),
                'open': round(open_price, 2),
                'high': round(high_price, 2),
                'low': round(low_price, 2),
                'close': round(close_price, 2),
                'volume': round(volume, 2),
                'symbol': f'BTC/USDT_{condition}'
            })
        
        df = pd.DataFrame(data)
        
        # 保存数据
        filename = f"{self.data_directory}/BTC_USDT_1d_{days}days_{condition}.json"
        output = {
            "metadata": {
                "symbol": f"BTC/USDT_{condition}",
                "timeframe": "1d",
                "days": days,
                "data_points": len(df),
                "collection_time": datetime.now().isoformat(),
                "market_condition": condition,
                "trend": params['trend'],
                "volatility": params['volatility']
            },
            "data": df.to_dict('records')
        }
        
        with open(filename, 'w') as f:
            json.dump(output, f, indent=2)
        
        print(f"  ✅ {condition}: {len(df)} 个数据点")

if __name__ == "__main__":
    collector = FixedDataCollector()
    
    print("🚀 开始生成大规模高质量数据...")
    
    # 生成主要数据
    print("\n" + "="*50)
    collector.generate_high_quality_data('BTC/USDT', 730)  # 2年数据
    
    # 生成多种市场条件数据
    print("\n" + "="*50)
    collector.generate_multiple_market_conditions()
    
    print(f"\n✅ 数据生成完成!")
    print("📁 所有数据保存在: real_market_data/ 目录")
    print("🎯 现在可以运行大规模AI优化了!")
