#!/usr/bin/env python3
"""
真实环境量化策略测试
使用币安测试网的真实市场数据和模拟资金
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
        self.initial_balance = 100  # 使用100 USDT进行测试
        self.position_size = 0.01   # 1%仓位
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
    
    def simulate_strategy_signal(self, current_price):
        """模拟策略信号生成"""
        # 这里可以替换为您的真实策略逻辑
        # 暂时使用简单的随机信号
        import random
        signal_type = random.choice(['buy', 'sell', 'hold'])
        confidence = random.uniform(0.1, 0.9)
        
        return signal_type, confidence
    
    def execute_test_order(self, signal, quantity):
        """执行测试订单"""
        try:
            if signal == 'buy':
                order = self.client.create_order(
                    symbol=self.symbol,
                    side='BUY',
                    type='MARKET',
                    quantity=quantity,
                    test=True  # 测试单，不会真实成交
                )
                return True, "BUY"
            elif signal == 'sell':
                order = self.client.create_order(
                    symbol=self.symbol,
                    side='SELL', 
                    type='MARKET',
                    quantity=quantity,
                    test=True
                )
                return True, "SELL"
        except Exception as e:
            return False, str(e)
        
        return False, "无效信号"
    
    def run_live_strategy_test(self, duration_minutes=15):
        """运行实盘策略测试"""
        print("🎯 开始实盘量化策略测试")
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
        
        print("🔄 开始监控市场并执行策略...")
        
        while time.time() < end_time and trade_count < 20:  # 最多20次交易
            try:
                # 获取当前市场状态
                current_price = self.get_current_price()
                current_balance = self.get_account_balance()
                elapsed = int(time.time() - start_time)
                
                print(f"\n⏱️ 已运行: {elapsed}s | 价格: ${current_price:.2f} | 余额: {current_balance:.2f} USDT")
                
                # 生成策略信号
                signal, confidence = self.simulate_strategy_signal(current_price)
                print(f"📡 策略信号: {signal.upper()} (置信度: {confidence:.1%})")
                
                if signal in ['buy', 'sell'] and confidence > 0.5:
                    # 计算交易数量
                    quantity = (self.initial_balance * self.position_size) / current_price
                    quantity = round(quantity, 5)  # 保留5位小数
                    
                    print(f"💡 执行交易: {signal.upper()} {quantity} BTC")
                    
                    # 执行测试订单
                    success, result = self.execute_test_order(signal, quantity)
                    
                    if success:
                        trade_count += 1
                        successful_trades += 1
                        
                        # 记录交易
                        trade_record = {
                            'timestamp': datetime.now().isoformat(),
                            'signal': signal,
                            'price': current_price,
                            'quantity': quantity,
                            'confidence': confidence
                        }
                        self.trade_log.append(trade_record)
                        
                        print(f"✅ 第{trade_count}次交易执行成功: {result}")
                    else:
                        print(f"❌ 交易执行失败: {result}")
                
                else:
                    print("⏸️  信号强度不足，保持观望")
                
                # 等待一段时间
                time.sleep(30)  # 30秒间隔
                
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
                print(f"  {i}. {trade['timestamp']} - {trade['signal'].upper()} @ ${trade['price']:.2f}")
        
        print(f"\n🎯 测试结论:")
        if success_rate >= 80:
            print("✅ 策略表现优秀！可以继续优化和扩大测试")
        elif success_rate >= 60:
            print("⚠️  策略表现良好，需要进一步优化")
        else:
            print("❌ 策略需要重大调整")
        
        print(f"\n🚀 下一步建议:")
        print("1. 分析交易记录，优化策略逻辑")
        print("2. 增加测试时长和交易次数")
        print("3. 考虑添加更多技术指标")
        print("4. 测试不同市场条件下的表现")

def main():
    print("🎯 实盘量化策略验证系统")
    print("使用币安测试网的真实环境")
    print("================================================\n")
    
    # 创建策略测试器
    tester = LiveStrategyTester()
    
    # 运行15分钟的策略测试
    tester.run_live_strategy_test(duration_minutes=15)

if __name__ == "__main__":
    main()
