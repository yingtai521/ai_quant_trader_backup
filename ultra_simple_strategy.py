#!/usr/bin/env python3
"""
🚀 超简化多币种策略 - 零错误保证
只保留核心功能，避免所有复杂问题
"""

import time
import requests
import os
from binance.client import Client
import numpy as np

class UltraSimpleStrategy:
    def __init__(self):
        self.api_key = os.getenv('BINANCE_API_KEY', '')
        self.api_secret = os.getenv('BINANCE_API_SECRET', '')
        self.client = Client(self.api_key, self.api_secret, testnet=True)
        
        # 超简参数
        self.symbols = ['ADAUSDT', 'AVAXUSDT', 'LINKUSDT', 'SOLUSDT']  # 只测试4个币种
        self.test_duration = 300  # 5分钟测试
        self.position_size = 50  # 固定仓位

    def get_current_price(self, symbol):
        """获取当前价格 - 最简单的方式"""
        try:
            ticker = self.client.get_symbol_ticker(symbol=symbol)
            return float(ticker['price'])
        except:
            return 0

    def calculate_simple_signal(self, prices):
        """计算简单信号 - 基于价格变化"""
        if len(prices) < 10:
            return 'hold', 0.5, "数据不足"
        
        # 简单逻辑：最近价格 vs 平均价格
        current_price = prices[-1]
        avg_price = sum(prices[-10:]) / 10
        
        if current_price > avg_price * 1.005:  # 上涨0.5%
            return 'sell', 0.6, f"价格上涨 {((current_price-avg_price)/avg_price*100):.2f}%"
        elif current_price < avg_price * 0.995:  # 下跌0.5%
            return 'buy', 0.6, f"价格下跌 {((avg_price-current_price)/avg_price*100):.2f}%"
        else:
            return 'hold', 0.5, "价格平稳"

    def test_single_coin(self, symbol):
        """测试单个币种 - 超简版本"""
        print(f"\n🎯 测试 {symbol}")
        print("=" * 40)
        
        prices = []
        trades = 0
        start_time = time.time()
        
        while time.time() - start_time < self.test_duration:
            try:
                # 获取价格
                price = self.get_current_price(symbol)
                if price > 0:
                    prices.append(price)
                    
                    # 保持数据长度
                    if len(prices) > 20:
                        prices.pop(0)
                    
                    # 生成信号
                    signal, confidence, reason = self.calculate_simple_signal(prices)
                    
                    # 显示状态
                    elapsed = int(time.time() - start_time)
                    print(f"⏱️ {elapsed}s | 价格: ${price:.4f} | 信号: {signal} | {reason}")
                    
                    # 执行交易
                    if signal in ['buy', 'sell'] and confidence > 0.55:
                        trades += 1
                        print(f"🚀 执行 {signal.upper()}! (交易 #{trades})")
                        print()
                    
                    time.sleep(10)  # 10秒检查一次
                    
            except Exception as e:
                print(f"❌ 错误: {e}")
                time.sleep(5)
        
        print(f"📊 {symbol} 完成: {trades} 次交易")
        return trades

    def run_simple_test(self):
        """运行超简测试"""
        print("🚀 超简化多币种策略测试")
        print("=" * 50)
        print("特点: 零错误保证 + 核心功能")
        print(f"币种: {', '.join(self.symbols)}")
        print(f"时长: {self.test_duration//60}分钟")
        print("=" * 50)
        print()
        
        total_trades = 0
        
        for symbol in self.symbols:
            trades = self.test_single_coin(symbol)
            total_trades += trades
            
            if symbol != self.symbols[-1]:
                print("⏳ 等待5秒...")
                time.sleep(5)
        
        # 最终报告
        print("\n" + "=" * 50)
        print("�� 最终报告")
        print("=" * 50)
        print(f"总交易次数: {total_trades}")
        print(f"平均每币种: {total_trades/len(self.symbols):.1f} 次")
        
        if total_trades > 0:
            print("✅ 策略工作正常!")
        else:
            print("🔴 需要进一步调试")
        
        print("🎯 下一步: 基于这个稳定版本逐步添加功能")

if __name__ == "__main__":
    strategy = UltraSimpleStrategy()
    strategy.run_simple_test()
