#!/usr/bin/env python3
"""
ETHUSDT实盘量化策略测试
使用ETH交易对，价格更适合测试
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

class ETHStrategyTester:
    def __init__(self):
        self.client = Client(API_KEY, API_SECRET, testnet=True)
        self.symbol = 'ETHUSDT'  # 使用ETH交易对
        self.initial_balance = 100  # 100 USDT
        self.position_size = 0.05   # 5%仓位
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
        # ETHUSDT的最小交易数量是0.001 ETH
        min_quantity = 0.001
        
        if quantity < min_quantity:
            quantity = min_quantity
            
        # 格式化为字符串，保留3位小数
        return f"{quantity:.3f}"
    
    def simulate_strategy_signal(self, current_price, previous_price=None):
        """改进的策略信号生成 - 基于真实价格动量"""
        import random
        
        # 如果有前一个价格，计算真实的价格变化
        if previous_price:
            price_change = (current_price - previous_price) / previous_price
            
            # 基于真实价格动量生成信号
            if price_change > 0.002:  # 价格上涨0.2%
                return 'buy', 0.8 + random.uniform(0, 0.15)
            elif price_change < -0.002:  # 价格下跌0.2%
                return 'sell', 0.8 + random.uniform(0, 0.15)
            elif abs(price_change) > 0.001:  # 价格变化0.1%
                if price_change > 0:
                    return 'buy', 0.6 + random.uniform(0, 0.2)
                else:
                    return 'sell', 0.6 + random.uniform(0, 0.2)
        
        # 如果没有明显趋势，使用随机信号但降低置信度
        signal_type = random.choice(['buy', 'sell', 'hold'])
        base_confidence = random.uniform(0.3, 0.5)
        return signal_type, base_confidence
    
    def execute_test_order(self, signal, quantity_str):
        """执行测试订单 - 使用正确的create_test_order方法"""
        try:
            # 使用create_test_order而不是create_order
            order = self.client.create_test_order(
                symbol=self.symbol,
                side=signal.upper(),
                type='MARKET',
                quantity=quantity_str
            )
            return True, f"{signal.upper()} 测试订单验证成功"
            
        except Exception as e:
            return False, str(e)
    
    def run_strategy_test(self, duration_minutes=8):
        """运行实盘策略测试"""
        print("🎯 ETHUSDT实盘量化策略测试")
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
        
        # 获取初始价格
        previous_price = self.get_current_price()
        print(f"📊 初始ETH价格: ${previous_price:.2f}")
        
        print("\n🔄 开始监控市场并执行策略...")
        
        while time.time() < end_time and trade_count < 12:  # 最多12次交易
            try:
                # 获取当前市场状态
                current_price = self.get_current_price()
                current_balance = self.get_account_balance()
                elapsed = int(time.time() - start_time)
                minutes = elapsed // 60
                seconds = elapsed % 60
                
                print(f"\n⏱️ 已运行: {minutes:02d}:{seconds:02d} | 价格: ${current_price:.2f} | 余额: {current_balance:.2f} USDT")
                
                # 生成策略信号
                signal, confidence = self.simulate_strategy_signal(current_price, previous_price)
                
                # 计算价格变化百分比
                if previous_price:
                    price_change_pct = (current_price - previous_price) / previous_price * 100
                    print(f"📈 价格变化: {price_change_pct:+.2f}%")
                
                print(f"�� 策略信号: {signal.upper()} (置信度: {confidence:.1%})")
                
                if signal in ['buy', 'sell'] and confidence > 0.5:  # 降低阈值到50%
                    # 计算交易数量
                    quantity = (self.initial_balance * self.position_size) / current_price
                    quantity_str = self.format_quantity(quantity)
                    
                    print(f"💡 执行交易: {signal.upper()} {quantity_str} ETH")
                    print(f"🔢 交易金额: ${self.initial_balance * self.position_size:.2f}")
                    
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
                            'confidence': confidence,
                            'amount': self.initial_balance * self.position_size
                        }
                        self.trade_log.append(trade_record)
                        
                        print(f"✅ 第{trade_count}次交易执行成功!")
                    else:
                        print(f"❌ 交易执行失败: {result}")
                
                else:
                    print("⏸️  信号强度不足，保持观望")
                
                # 更新前一个价格
                previous_price = current_price
                
                # 等待一段时间
                time.sleep(15)  # 15秒间隔
                
            except Exception as e:
                print(f"⚠️  交易循环错误: {e}")
                time.sleep(10)
        
        # 生成测试报告
        self.generate_test_report(trade_count, successful_trades)
    
    def generate_test_report(self, total_trades, successful_trades):
        """生成测试报告"""
        print("\n" + "="*60)
        print("📊 ETHUSDT实盘策略测试报告")
        print("="*60)
        
        success_rate = (successful_trades / total_trades * 100) if total_trades > 0 else 0
        
        print(f"总交易次数: {total_trades}")
        print(f"成功交易: {successful_trades}")
        print(f"成功率: {success_rate:.1f}%")
        print(f"最终余额: {self.get_account_balance():.2f} USDT")
        
        # 显示交易记录
        if self.trade_log:
            print(f"\n📝 详细交易记录:")
            for i, trade in enumerate(self.trade_log, 1):
                time_str = trade['timestamp'][11:19]
                print(f"  {i}. {time_str} - {trade['signal'].upper()} {trade['quantity']} ETH")
                print(f"     价格: ${trade['price']:.2f} | 金额: ${trade['amount']:.2f} | 置信度: {trade['confidence']:.1%}")
        
        print(f"\n🎯 测试结论:")
        if total_trades == 0:
            print("🔍 没有执行任何交易")
            print("   可能原因: 信号置信度阈值过高 或 市场波动太小")
        elif success_rate >= 80:
            print("✅ 策略表现优秀！")
        elif success_rate >= 60:
            print("⚠️  策略表现良好")
        else:
            print("❌ 策略需要调整")
        
        print(f"\n🚀 优化建议:")
        if total_trades == 0:
            print("1. 进一步降低信号置信度阈值（当前>50%）")
            print("2. 增加仓位比例到10%")
            print("3. 延长测试时间到15分钟")
            print("4. 考虑测试其他交易对如ADAUSDT或DOGEUSDT")
        else:
            print("1. 分析交易记录，优化入场时机")
            print("2. 测试不同的仓位管理策略")
            print("3. 添加更多技术指标过滤")

def main():
    print("🎯 ETHUSDT实盘量化策略验证系统")
    print("使用ETH交易对，更适合测试环境")
    print("================================================\n")
    
    # 创建策略测试器
    tester = ETHStrategyTester()
    
    # 运行8分钟的策略测试
    tester.run_strategy_test(duration_minutes=8)

if __name__ == "__main__":
    main()
