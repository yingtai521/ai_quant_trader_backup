#!/usr/bin/env python3
"""
📊 实时监控策略执行
查看每个条件的实际计算结果
"""

import time
import requests
import os
from binance.client import Client

def real_time_monitor():
    print("📊 实时策略监控启动")
    print("=" * 50)
    
    # 币安API配置
    api_key = os.getenv('BINANCE_API_KEY', '')
    api_secret = os.getenv('BINANCE_API_SECRET', '')
    
    try:
        client = Client(api_key, api_secret, testnet=True)
        
        symbols = ['ADAUSDT', 'AVAXUSDT', 'LINKUSDT', 'SOLUSDT']
        
        for symbol in symbols:
            print(f"\n🎯 监控 {symbol}:")
            try:
                # 获取K线数据
                klines = client.get_historical_klines(symbol, Client.KLINE_INTERVAL_1MINUTE, "20 minutes ago UTC")
                if len(klines) >= 15:
                    prices = [float(k[4]) for k in klines]  # 收盘价
                    current_price = prices[-1]
                    
                    # 计算布林带
                    import numpy as np
                    if len(prices) >= 20:
                        period = 20
                        sma = np.mean(prices[-period:])
                        std = np.std(prices[-period:])
                        upper_band = sma + 2 * std
                        lower_band = sma - 2 * std
                        
                        # 计算当前位置
                        if upper_band != lower_band:
                            position = (current_price - lower_band) / (upper_band - lower_band)
                        else:
                            position = 0.5
                        
                        # 计算波动率
                        price_changes = []
                        for i in range(1, len(prices)):
                            change = abs((prices[i] - prices[i-1]) / prices[i-1] * 100)
                            price_changes.append(change)
                        volatility = sum(price_changes) / len(price_changes) if price_changes else 0
                        
                        print(f"   当前价格: ${current_price:.4f}")
                        print(f"   布林带位置: {position:.2f}")
                        print(f"   波动率: {volatility:.4f}%")
                        
                        # 检查多头条件
                        cond1 = position < 0.5 and volatility > 0.005
                        cond2 = position < 0.4 and current_price > sma and volatility > 0.005
                        cond3 = position < -0.1 and volatility > 0.003
                        
                        print(f"   条件1 (位置<0.5 & 波动率>0.005%): {cond1}")
                        print(f"   条件2 (位置<0.4 & 价格>SMA & 波动率>0.005%): {cond2}")
                        print(f"   条件3 (位置<-0.1 & 波动率>0.003%): {cond3}")
                        
                        if cond1 or cond2 or cond3:
                            print(f"   🟢 应该产生BUY信号!")
                        else:
                            print(f"   🔴 不满足BUY条件")
                            
                    else:
                        print(f"   ⚠️  数据不足计算布林带")
                else:
                    print(f"   ⚠️  历史数据不足")
                    
            except Exception as e:
                print(f"   ❌ 监控失败: {e}")
                
    except Exception as e:
        print(f"❌ 连接失败: {e}")

if __name__ == "__main__":
    real_time_monitor()
