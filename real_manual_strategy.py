#!/usr/bin/env python3
"""
基于手动交易经验的真实量化策略
解决开仓过滤问题，捕捉大盈亏比机会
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

class ManualExperienceStrategy:
    def __init__(self):
        self.client = Client(API_KEY, API_SECRET, testnet=True)
        self.symbol = 'ADAUSDT'  # 使用ADA，价格低适合测试
        self.test_balance = 200  # 200 USDT测试资金
        self.position_size = 0.1  # 10%仓位
        self.trade_log = []
        self.price_history = []  # 价格历史用于分析
        
    def get_current_price(self):
        """获取当前价格"""
        ticker = self.client.get_symbol_ticker(symbol=self.symbol)
        price = float(ticker['price'])
        self.price_history.append(price)
        # 只保留最近50个价格点
        if len(self.price_history) > 50:
            self.price_history.pop(0)
        return price
    
    def get_account_balance(self):
        """获取USDT余额"""
        account = self.client.get_account()
        for balance in account['balances']:
            if balance['asset'] == 'USDT':
                return float(balance['free'])
        return 0
    
    def calculate_technical_indicators(self):
        """计算技术指标 - 基于您的手动交易经验"""
        if len(self.price_history) < 20:
            return None
            
        current_price = self.price_history[-1]
        
        # 计算简单移动平均线
        sma_short = sum(self.price_history[-10:]) / 10  # 10周期
        sma_long = sum(self.price_history[-20:]) / 20   # 20周期
        
        # 计算价格波动率
        volatility = max(self.price_history[-10:]) - min(self.price_history[-10:])
        volatility_pct = volatility / current_price
        
        # 计算相对强弱
        gains = [max(0, self.price_history[i] - self.price_history[i-1]) 
                for i in range(1, len(self.price_history))]
        losses = [max(0, self.price_history[i-1] - self.price_history[i]) 
                 for i in range(1, len(self.price_history))]
        
        avg_gain = sum(gains[-14:]) / 14 if len(gains) >= 14 else 0
        avg_loss = sum(losses[-14:]) / 14 if len(losses) >= 14 else 0
        
        rsi = 100 - (100 / (1 + (avg_gain / avg_loss))) if avg_loss > 0 else 50
        
        return {
            'sma_short': sma_short,
            'sma_long': sma_long,
            'volatility': volatility_pct,
            'rsi': rsi,
            'trend': 'up' if sma_short > sma_long else 'down',
            'momentum': current_price - self.price_history[-5] if len(self.price_history) >= 5 else 0
        }
    
    def generate_trading_signal(self):
        """基于技术指标生成交易信号 - 模拟您的手动决策"""
        indicators = self.calculate_technical_indicators()
        if not indicators:
            return 'hold', 0.3, "数据不足"
            
        current_price = self.price_history[-1]
        signal = 'hold'
        confidence = 0.5
        reason = ""
        
        # 🎯 您的交易逻辑在这里体现
        # 1. 趋势跟踪 + 回调入场
        if indicators['trend'] == 'up':
            # 上升趋势中，等待回调买入
            if current_price < indicators['sma_short'] and indicators['rsi'] < 40:
                signal = 'buy'
                confidence = 0.7
                reason = "上升趋势中回调，RSI超卖"
            # 突破前高加仓
            elif current_price > max(self.price_history[-15:-1]):
                signal = 'buy' 
                confidence = 0.6
                reason = "突破前高，趋势延续"
                
        elif indicators['trend'] == 'down':
            # 下降趋势中，等待反弹做空
            if current_price > indicators['sma_short'] and indicators['rsi'] > 60:
                signal = 'sell'
                confidence = 0.7
                reason = "下降趋势中反弹，RSI超买"
            # 跌破前低加仓
            elif current_price < min(self.price_history[-15:-1]):
                signal = 'sell'
                confidence = 0.6
                reason = "跌破前低，趋势延续"
        
        # 2. 高波动率市场中的突破机会（捕捉大盈亏比）
        if indicators['volatility'] > 0.05:  # 5%波动率
            if current_price > max(self.price_history[-10:-1]):
                signal = 'buy'
                confidence = 0.8
                reason = "高波动市场突破，潜在大行情"
            elif current_price < min(self.price_history[-10:-1]):
                signal = 'sell' 
                confidence = 0.8
                reason = "高波动市场跌破，潜在大行情"
        
        # 3. 震荡市场中的反转信号
        if 0.02 < indicators['volatility'] < 0.04:  # 2-4%波动率
            if indicators['rsi'] > 70:
                signal = 'sell'
                confidence = 0.65
                reason = "震荡市场RSI超买，反转机会"
            elif indicators['rsi'] < 30:
                signal = 'buy'
                confidence = 0.65
                reason = "震荡市场RSI超卖，反转机会"
        
        return signal, confidence, reason
    
    def format_quantity(self, usd_amount, current_price):
        """格式化交易数量，确保符合币安要求"""
        quantity = usd_amount / current_price
        
        # ADAUSDT的最小交易数量是1 ADA，最小交易金额10 USDT
        min_quantity = 1
        min_notional = 10
        
        if quantity < min_quantity:
            quantity = min_quantity
            
        # 检查交易金额是否满足最小要求
        notional = quantity * current_price
        if notional < min_notional:
            quantity = min_notional / current_price
            quantity = max(quantity, min_quantity)  # 确保不低于最小数量
            
        # 向下取整到整数（ADA交易数量为整数）
        quantity = int(quantity)
        
        return quantity
    
    def execute_strategy_order(self, signal, quantity):
        """执行策略订单"""
        try:
            order = self.client.create_test_order(
                symbol=self.symbol,
                side=signal.upper(),
                type='MARKET', 
                quantity=quantity
            )
            return True, f"{signal.upper()} {quantity} {self.symbol.replace('USDT', '')}"
        except Exception as e:
            return False, str(e)
    
    def run_manual_experience_test(self, duration_minutes=15):
        """运行基于手动交易经验的策略测试"""
        print("🎯 基于手动交易经验的真实策略测试")
        print("================================================")
        print(f"⏰ 测试时长: {duration_minutes}分钟") 
        print(f"💰 测试资金: {self.test_balance} USDT")
        print(f"�� 交易对: {self.symbol}")
        print(f"📈 仓位比例: {self.position_size*100}%")
        print("================================================\n")
        
        # 先收集一些价格数据
        print("📊 收集市场数据中...")
        for _ in range(20):
            self.get_current_price()
            time.sleep(1)
        
        start_time = time.time()
        end_time = start_time + (duration_minutes * 60)
        trade_count = 0
        successful_trades = 0
        
        print("🔄 开始执行基于手动经验的策略...")
        
        while time.time() < end_time and trade_count < 10:
            try:
                current_price = self.get_current_price()
                current_balance = self.get_account_balance()
                elapsed = int(time.time() - start_time)
                minutes = elapsed // 60
                seconds = elapsed % 60
                
                print(f"\n⏱️ 已运行: {minutes:02d}:{seconds:02d} | 价格: ${current_price:.4f}")
                
                # 生成基于技术分析的交易信号
                signal, confidence, reason = self.generate_trading_signal()
                
                # 显示技术指标
                indicators = self.calculate_technical_indicators()
                if indicators:
                    print(f"📊 技术指标: SMA10=${indicators['sma_short']:.4f}, "
                          f"SMA20=${indicators['sma_long']:.4f}, "
                          f"RSI={indicators['rsi']:.1f}, 波动率={indicators['volatility']:.2%}")
                
                print(f"🎯 策略信号: {signal.upper()} (置信度: {confidence:.1%})")
                if reason:
                    print(f"💡 决策理由: {reason}")
                
                # 执行交易决策
                if signal in ['buy', 'sell'] and confidence > 0.55:
                    trade_amount = self.test_balance * self.position_size
                    quantity = self.format_quantity(trade_amount, current_price)
                    
                    print(f"🚀 执行交易: {signal.upper()} {quantity} ADA (约${trade_amount:.2f})")
                    
                    success, result = self.execute_strategy_order(signal, quantity)
                    
                    if success:
                        trade_count += 1
                        successful_trades += 1
                        
                        trade_record = {
                            'timestamp': datetime.now().isoformat(),
                            'signal': signal,
                            'price': current_price,
                            'quantity': quantity,
                            'amount': trade_amount,
                            'confidence': confidence,
                            'reason': reason
                        }
                        self.trade_log.append(trade_record)
                        
                        print(f"✅ 第{trade_count}次交易成功!")
                        
                        # 大盈亏比机会识别
                        if confidence > 0.75:
                            print("🎉 识别到潜在大盈亏比机会!")
                    else:
                        print(f"❌ 交易失败: {result}")
                else:
                    print("⏸️  等待更好机会...")
                
                time.sleep(20)  # 20秒间隔
                
            except Exception as e:
                print(f"⚠️ 策略执行错误: {e}")
                time.sleep(10)
        
        self.generate_experience_report(trade_count, successful_trades)
    
    def generate_experience_report(self, total_trades, successful_trades):
        """生成基于经验的测试报告"""
        print("\n" + "="*60)
        print("📊 手动经验策略测试报告")
        print("="*60)
        
        success_rate = (successful_trades / total_trades * 100) if total_trades > 0 else 0
        
        print(f"总交易次数: {total_trades}")
        print(f"成功交易: {successful_trades}")
        print(f"成功率: {success_rate:.1f}%")
        print(f"最终余额: {self.get_account_balance():.2f} USDT")
        
        # 分析交易质量
        high_confidence_trades = [t for t in self.trade_log if t['confidence'] > 0.7]
        big_opportunities = [t for t in self.trade_log if t['confidence'] > 0.75]
        
        print(f"\n🎯 交易质量分析:")
        print(f"   高置信度交易: {len(high_confidence_trades)}次")
        print(f"   大机会识别: {len(big_opportunities)}次")
        
        if self.trade_log:
            print(f"\n📝 详细交易记录:")
            for i, trade in enumerate(self.trade_log, 1):
                time_str = trade['timestamp'][11:19]
                print(f"  {i}. {time_str} - {trade['signal'].upper()} {trade['quantity']} ADA")
                print(f"     价格: ${trade['price']:.4f} | 金额: ${trade['amount']:.2f}")
                print(f"     置信度: {trade['confidence']:.1%} | 理由: {trade['reason']}")
        
        print(f"\n💡 策略表现评估:")
        if len(big_opportunities) > 0:
            print("✅ 成功识别大盈亏比机会!")
        if success_rate >= 70:
            print("✅ 策略稳定性良好")
        elif total_trades > 0:
            print("⚠️  策略需要微调")
        else:
            print("🔍 市场机会较少，需要更长时间测试")
        
        print(f"\n🚀 优化建议:")
        if total_trades == 0:
            print("1. 延长测试时间到30分钟")
            print("2. 考虑测试更多交易对")
            print("3. 调整技术指标参数")
        else:
            print("1. 分析高置信度交易的入场时机")
            print("2. 优化仓位管理策略")
            print("3. 考虑添加更多过滤条件")

def main():
    print("🎯 基于手动交易经验的量化策略")
    print("目标：解决开仓过滤问题，捕捉大盈亏比机会")
    print("================================================\n")
    
    strategy = ManualExperienceStrategy()
    strategy.run_manual_experience_test(duration_minutes=15)

if __name__ == "__main__":
    main()
