#!/usr/bin/env python3
"""
真实环境策略测试
使用币安测试网的真实市场数据和模拟资金
"""

import os
import time
import json
from binance.client import Client
from binance.enums import *
from datetime import datetime

class RealEnvironmentStrategy:
    def __init__(self):
        self.client = Client(
            os.getenv('BINANCE_API_KEY'),
            os.getenv('BINANCE_API_SECRET'),
            testnet=True
        )
        self.symbol = 'BTCUSDT'
        self.test_balance = 50  # 测试资金50 USDT
        self.position_size = 0.1  # 仓位比例10%
        
    def get_current_price(self):
        """获取当前价格"""
        ticker = self.client.get_symbol_ticker(symbol=self.symbol)
        return float(ticker['price'])
    
    def get_account_balance(self):
        """获取账户余额"""
        account = self.client.get_account()
        for balance in account['balances']:
            if balance['asset'] == 'USDT':
                return float(balance['free'])
        return 0
    
    def place_test_order(self, side, quantity):
        """下测试单"""
        try:
            order = self.client.create_order(
                symbol=self.symbol,
                side=side,
                type='MARKET',
                quantity=quantity,
                test=True  # 测试单，不会真实成交
            )
            return order
        except Exception as e:
            print(f"❌ 下单失败: {e}")
            return None
    
    def run_real_environment_test(self, duration_minutes=10):
        """运行真实环境测试"""
        print("🎯 开始真实环境策略测试")
        print("================================================")
        
        start_time = time.time()
        end_time = start_time + (duration_minutes * 60)
        
        print(f"⏰ 测试时长: {duration_minutes}分钟")
        print(f"💰 测试资金: {self.test_balance} USDT")
        print(f"📊 交易对: {self.symbol}")
        
        trade_count = 0
        successful_trades = 0
        
        while time.time() < end_time:
            try:
                # 获取当前市场数据
                current_price = self.get_current_price()
                balance = self.get_account_balance()
                
                print(f"\n📈 当前价格: ${current_price:.2f} | 账户余额: {balance:.2f} USDT")
                
                # 模拟交易决策（基于价格波动）
                price_change = self.simulate_price_analysis(current_price)
                
                if price_change > 0.002:  # 价格上涨0.2%
                    # 模拟买入
                    quantity = (self.test_balance * self.position_size) / current_price
                    quantity = round(quantity, 5)  # 保留5位小数
                    
                    print(f"🟢 模拟买入信号 | 数量: {quantity} BTC")
                    order = self.place_test_order('BUY', quantity)
                    
                    if order:
                        trade_count += 1
                        successful_trades += 1
                        print("✅ 模拟买入订单提交成功")
                
                elif price_change < -0.002:  # 价格下跌0.2%
                    # 模拟卖出
                    quantity = (self.test_balance * self.position_size) / current_price
                    quantity = round(quantity, 5)
                    
                    print(f"🔴 模拟卖出信号 | 数量: {quantity} BTC")
                    order = self.place_test_order('SELL', quantity)
                    
                    if order:
                        trade_count += 1
                        successful_trades += 1
                        print("✅ 模拟卖出订单提交成功")
                
                # 等待一段时间再继续
                time.sleep(30)  # 30秒间隔
                
            except Exception as e:
                print(f"❌ 交易执行错误: {e}")
                time.sleep(10)
        
        # 测试结果统计
        print("\n================================================")
        print("📊 真实环境测试报告")
        print("================================================")
        print(f"总交易次数: {trade_count}")
        print(f"成功交易: {successful_trades}")
        success_rate = (successful_trades / trade_count * 100) if trade_count > 0 else 0
        print(f"成功率: {success_rate:.1f}%")
        print(f"最终余额: {self.get_account_balance():.2f} USDT")
        
        return trade_count, success_rate
    
    def simulate_price_analysis(self, current_price):
        """模拟价格分析（基于实时市场数据）"""
        # 这里可以添加真实的技术分析逻辑
        # 暂时使用随机波动模拟
        import random
        return random.uniform(-0.005, 0.005)

def main():
    print("🎯 真实环境策略验证")
    print("使用币安测试网的真实市场数据和模拟资金")
    print("================================================\n")
    
    # 检查API配置
    api_key = os.getenv('BINANCE_API_KEY')
    api_secret = os.getenv('BINANCE_API_SECRET')
    
    if not api_key or not api_secret:
        print("❌ 请先配置币安测试网API:")
        print("1. 访问: https://testnet.binance.vision/")
        print("2. 生成API Key和Secret")
        print("3. 设置环境变量:")
        print("   export BINANCE_API_KEY='您的API_KEY'")
        print("   export BINANCE_API_SECRET='您的API_SECRET'")
        return
    
    strategy = RealEnvironmentStrategy()
    
    # 运行10分钟真实环境测试
    strategy.run_real_environment_test(duration_minutes=10)

if __name__ == "__main__":
    main()
