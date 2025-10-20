#!/usr/bin/env python3
"""
🔍 深度市场数据分析
找出为什么没有交易信号的根本原因
"""

import requests
import time
from binance.client import Client
import os

def deep_analyze_market():
    print("🔍 深度市场数据分析")
    print("=" * 50)
    
    # 币安API配置
    api_key = os.getenv('BINANCE_API_KEY', '')
    api_secret = os.getenv('BINANCE_API_SECRET', '')
    
    try:
        client = Client(api_key, api_secret, testnet=True)
        
        symbols = ['ADAUSDT', 'DOTUSDT', 'AVAXUSDT', 'LINKUSDT', 'UNIUSDT', 'XRPUSDT', 'DOGEUSDT', 'SOLUSDT']
        
        for symbol in symbols:
            print(f"\n📊 分析 {symbol}:")
            try:
                # 获取当前价格
                ticker = client.get_symbol_ticker(symbol=symbol)
                current_price = float(ticker['price'])
                print(f"   当前价格: ${current_price}")
                
                # 获取K线数据计算波动率
                klines = client.get_historical_klines(symbol, Client.KLINE_INTERVAL_1MINUTE, "10 minutes ago UTC")
                if len(klines) >= 10:
                    prices = [float(k[4]) for k in klines]  # 收盘价
                    
                    # 计算波动率
                    price_changes = []
                    for i in range(1, len(prices)):
                        change = (prices[i] - prices[i-1]) / prices[i-1] * 100
                        price_changes.append(abs(change))
                    
                    if price_changes:
                        volatility = sum(price_changes) / len(price_changes)
                        print(f"   10分钟波动率: {volatility:.4f}%")
                        
                        # 判断是否满足交易条件
                        if volatility < 0.02:
                            print(f"   ❌ 波动率{volatility:.4f}% < 0.02%阈值 - 被窄幅震荡过滤")
                        else:
                            print(f"   ✅ 波动率{volatility:.4f}% ≥ 0.02%阈值 - 应该产生交易")
                    else:
                        print(f"   ⚠️  无法计算波动率")
                else:
                    print(f"   ⚠️  数据不足")
                    
            except Exception as e:
                print(f"   ❌ 获取数据失败: {e}")
                
    except Exception as e:
        print(f"❌ 连接币安API失败: {e}")
        print("💡 可能原因: API密钥问题、网络连接问题")

if __name__ == "__main__":
    deep_analyze_market()
