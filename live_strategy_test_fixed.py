#!/usr/bin/env python3
"""
修复版实盘量化策略测试
解决数量格式问题，优化交易逻辑
"""

import os
import time
import json
from binance.client import Client
from binance.enums import *
from datetime import datetime

# 🔑 配置您的API密钥
API_KEY = "HgNsmibVp3vkvLxU9fz8L4B7fuZC3AQeh6POTTY6bIOLSQLDvcvw3NiCziTtrbju"
API_SECRET = "PNd4dfa0jxmOitktKBbzjkDr1W8krPaLeq1x7kB0jC0fTUNB7Hv0Je7ZcTtd3m9z"

class LiveStrategyTester:
    def __init__(self):
        self.client = Client(API_KEY, API_SECRET, testnet=True)
        self.symbol = 'BTCUSDT'
        self.initial_balance = 500  # 增加到500 USDT进行测试
        self.position_size = 0.02   # 2%仓位
        self.trade_log = []
        
    def get_current_price(self):
        """获取当前价格"""
        ticker = self.client.get_symbol_ticker(symbol=self.symbol)
        return float(ticker['price'])
    
    def get_account_balance(self):
        """获取USDT余额"""
        account = self.client.get_account()
        for balance in account['balances']:
            if balance['asset'] == 'USDT':
                return float(balance['free'])
        return 0
    
    def format_quantity(self, quantity):
        """格式化交易数量，确保符合币安要求"""
        # BTCUSDT的最小交易数量是0.00001 BTC
        min_quantity = 0.00001
        
        if quantity < min_quantity:
            quantity = min_quantity
            
        # 格式化为字符串，保留5位小数
        return f"{quantity:.5f}"
    
    def simulate_strategy_signal(self, current_price, previous_price=None):
        """改进的策略信号生成"""
        import random
        
        # 简单的价格动量策略
        if previous_price:
            price_change = (current_price - previous_price) / previous_price
            
            if price_change > 0.001:  # 价格上涨0.1%
                return 'buy', 0.7 + random.uniform(0, 0.2)
            elif price_change < -0.001:  # 价格下跌0.1%
                return 'sell', 0.7 + random.uniform(0, 0.2)
        
        # 如果没有明显趋势，随机信号但降低置信度
        signal_type = random.choice(['buy', 'sell', 'hold'])
        confidence = random.uniform(0.3, 0.6)
        
        return signal_type, confidence
    
    def execute_test_order(self, signal, quantity_str):
        """执行测试订单"""
        try:
            if signal == 'buy':
                order = self.client.create_order(
                    symbol=self.symbol,
                    side='BUY',
                    type='MARKET',
                    quantity=quantity_str,
                    test=True  # 测试单，不会真实成交
                )
                return True, "BUY"
            elif signal == 'sell':
                order = self.client.create_order(
                    symbol=self.symbol,
                    side='SELL', 
                    type='MARKET',
                    quantity=quantity_str,
                    test=True
                )
                return True, "SELL"
        except Exception as e:
            return False, str(e)
        
        return False, "无效信号"
    
    def run_live_strategy_test(self, duration_minutes=10):
        """运行实盘策略测试"""
        print("🎯 修复版实盘量化策略测试")
        print("================================================")
        print(f"⏰ 测试时长: {duration_minutes}分钟")
        print(f"💰 测试资金: {self.initial_balance} USDT")
        print(f"📊 交易对: {self.symbol}")
        print(f"📈 仓位比例: {self.position_size*100}%")
        print("================================================\n")
        
        start_time = time.time()
        end_time = start_time + (duration_minutes * 60)
        trade_count = 0
        successful_trades = 0
        
        previous_price = self.get_current_price()
        
        print("🔄 开始监控市场并执行策略...")
        
        while time.time() < end_time and trade_count < 15:  # 最多15次交易
            try:
                # 获取当前市场状态
                current_price = self.get_current_price()
                current_balance = self.get_account_balance()
                elapsed = int(time.time() - start_time)
                
                print(f"\n⏱️ 已运行: {elapsed}s | 价格: ${current_price:.2f} | 余额: {current_balance:.2f} USDT")
                
                # 生成策略信号（使用价格动量）
                signal, confidence = self.simulate_strategy_signal(current_price, previous_price)
                print(f"📡 策略信号: {signal.upper()} (置信度: {confidence:.1%})")
                
                if signal in ['buy', 'sell'] and confidence > 0.6:
                    # 计算交易数量
                    quantity = (self.initial_balance * self.position_size) / current_price
                    quantity_str = self.format_quantity(quantity)
                    
                    print(f"💡 执行交易: {signal.upper()} {quantity_str} BTC")
                    print(f"🔢 原始数量: {quantity}, 格式化后: {quantity_str}")
                    
                    # 执行测试订单
                    success, result = self.execute_test_order(signal, quantity_str)
                    
                    if success:
                        trade_count += 1
                        successful_trades += 1
                        
                        # 记录交易
                        trade_record = {
                            'timestamp': datetime.now().isoformat(),
                            'signal': signal,
                            'price': current_price,
                            'quantity': quantity_str,
                            'confidence': confidence
                        }
                        self.trade_log.append(trade_record)
                        
                        print(f"✅ 第{trade_count}次交易执行成功: {result}")
                    else:
                        print(f"❌ 交易执行失败: {result}")
                
                else:
                    print("⏸️  信号强度不足，保持观望")
                
                # 更新前一个价格
                previous_price = current_price
                
                # 等待一段时间
                time.sleep(20)  # 20秒间隔
                
            except Exception as e:
                print(f"⚠️  交易循环错误: {e}")
                time.sleep(10)
        
        # 生成测试报告
        self.generate_test_report(trade_count, successful_trades)
    
    def generate_test_report(self, total_trades, successful_trades):
        """生成测试报告"""
        print("\n" + "="*50)
        print("📊 实盘策略测试报告")
        print("="*50)
        
        success_rate = (successful_trades / total_trades * 100) if total_trades > 0 else 0
        
        print(f"总交易次数: {total_trades}")
        print(f"成功交易: {successful_trades}")
        print(f"成功率: {success_rate:.1f}%")
        print(f"最终余额: {self.get_account_balance():.2f} USDT")
        
        # 显示交易记录
        if self.trade_log:
            print(f"\n📝 交易记录:")
            for i, trade in enumerate(self.trade_log, 1):
                print(f"  {i}. {trade['timestamp'][11:19]} - {trade['signal'].upper()} @ ${trade['price']:.2f} (数量: {trade['quantity']})")
        
        print(f"\n🎯 测试结论:")
        if success_rate >= 80:
            print("✅ 策略表现优秀！可以继续优化和扩大测试")
        elif success_rate >= 60:
            print("⚠️  策略表现良好，需要进一步优化")
        elif total_trades > 0:
            print("❌ 策略需要调整")
        else:
            print("🔍 没有执行交易，需要降低信号阈值")
        
        print(f"\n🚀 下一步建议:")
        if total_trades == 0:
            print("1. 降低信号置信度阈值（当前>60%）")
            print("2. 增加仓位比例")
            print("3. 延长测试时间")
        else:
            print("1. 分析交易记录，优化策略逻辑")
            print("2. 测试不同参数设置")
            print("3. 考虑添加真实的技术指标")

def main():
    print("🎯 修复版实盘量化策略验证系统")
    print("已解决数量格式问题，优化交易逻辑")
    print("================================================\n")
    
    # 创建策略测试器
    tester = LiveStrategyTester()
    
    # 运行10分钟的策略测试
    tester.run_live_strategy_test(duration_minutes=10)

if __name__ == "__main__":
    main()
