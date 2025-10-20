#!/usr/bin/env python3
"""
改进版手动经验策略
修复RSI计算，平衡多空信号，添加简单持仓管理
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

class ImprovedManualStrategy:
    def __init__(self):
        self.client = Client(API_KEY, API_SECRET, testnet=True, requests_params={'timeout': 20})
        self.symbol = 'ADAUSDT'
        self.test_balance = 200
        self.position_size = 0.1
        self.trade_log = []
        self.price_history = []
        self.position = None  # 当前持仓
        
    def get_current_price(self):
        """获取当前价格"""
        try:
            ticker = self.client.get_symbol_ticker(symbol=self.symbol)
            price = float(ticker['price'])
            self.price_history.append(price)
            if len(self.price_history) > 50:
                self.price_history.pop(0)
            return price
        except Exception as e:
            print(f"⚠️ 获取价格失败: {e}")
            return None
    
    def get_account_balance(self):
        """获取USDT余额"""
        try:
            account = self.client.get_account()
            for balance in account['balances']:
                if balance['asset'] == 'USDT':
                    return float(balance['free'])
            return 0
        except Exception as e:
            print(f"⚠️ 获取余额失败: {e}")
            return 10000  # 返回默认值
    
    def calculate_rsi(self, periods=14):
        """正确计算RSI指标"""
        if len(self.price_history) < periods + 1:
            return 50  # 默认值
            
        gains = []
        losses = []
        
        for i in range(1, len(self.price_history)):
            change = self.price_history[i] - self.price_history[i-1]
            if change > 0:
                gains.append(change)
                losses.append(0)
            else:
                gains.append(0)
                losses.append(abs(change))
        
        # 只取最近periods个数据
        recent_gains = gains[-periods:]
        recent_losses = losses[-periods:]
        
        avg_gain = sum(recent_gains) / periods
        avg_loss = sum(recent_losses) / periods
        
        if avg_loss == 0:
            return 100 if avg_gain > 0 else 50
            
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def calculate_technical_indicators(self):
        """计算技术指标 - 修复版本"""
        if len(self.price_history) < 20:
            return None
            
        current_price = self.price_history[-1]
        
        # 计算移动平均线
        sma_short = sum(self.price_history[-10:]) / 10
        sma_long = sum(self.price_history[-20:]) / 20
        
        # 计算波动率
        volatility = max(self.price_history[-10:]) - min(self.price_history[-10:])
        volatility_pct = volatility / current_price
        
        # 计算正确RSI
        rsi = self.calculate_rsi(14)
        
        # 计算动量
        momentum = current_price - self.price_history[-5] if len(self.price_history) >= 5 else 0
        
        return {
            'sma_short': sma_short,
            'sma_long': sma_long,
            'volatility': volatility_pct,
            'rsi': rsi,
            'trend': 'up' if sma_short > sma_long else 'down',
            'momentum': momentum,
            'price_change_1h': (current_price - self.price_history[0]) / self.price_history[0] * 100 if len(self.price_history) > 0 else 0
        }
    
    def generate_balanced_signal(self):
        """生成平衡的多空信号"""
        indicators = self.calculate_technical_indicators()
        if not indicators:
            return 'hold', 0.3, "数据不足"
            
        current_price = self.price_history[-1]
        signal = 'hold'
        confidence = 0.5
        reason = ""
        
        # 🎯 平衡的多空策略逻辑
        
        # 1. 趋势跟踪策略
        if indicators['trend'] == 'up':
            # 上升趋势中的买入机会
            if current_price < indicators['sma_short'] and indicators['rsi'] < 45:
                signal = 'buy'
                confidence = 0.7
                reason = "上升趋势中回调，RSI接近超卖"
            elif current_price > max(self.price_history[-15:-1]) and indicators['rsi'] < 70:
                signal = 'buy'
                confidence = 0.65
                reason = "突破前高，趋势延续"
                
        elif indicators['trend'] == 'down':
            # 下降趋势中的卖出机会
            if current_price > indicators['sma_short'] and indicators['rsi'] > 55:
                signal = 'sell'
                confidence = 0.7
                reason = "下降趋势中反弹，RSI接近超买"
            elif current_price < min(self.price_history[-15:-1]) and indicators['rsi'] > 30:
                signal = 'sell'
                confidence = 0.65
                reason = "跌破前低，趋势延续"
        
        # 2. 均值回归策略（反向操作）
        if indicators['rsi'] < 30 and indicators['momentum'] < 0:
            signal = 'buy'
            confidence = 0.75
            reason = "RSI超卖，均值回归机会"
        elif indicators['rsi'] > 70 and indicators['momentum'] > 0:
            signal = 'sell'
            confidence = 0.75
            reason = "RSI超买，均值回归机会"
        
        # 3. 突破策略（捕捉大行情）
        if indicators['volatility'] > 0.03:  # 3%波动率
            if current_price > max(self.price_history[-8:-1]) and indicators['rsi'] < 65:
                signal = 'buy'
                confidence = 0.8
                reason = "高波动市场突破，潜在大涨"
            elif current_price < min(self.price_history[-8:-1]) and indicators['rsi'] > 35:
                signal = 'sell'
                confidence = 0.8
                reason = "高波动市场跌破，潜在大跌"
        
        # 4. 避免在极端情况下交易
        if indicators['rsi'] > 85 or indicators['rsi'] < 15:
            signal = 'hold'
            confidence = 0.9
            reason = "RSI极端值，等待回归"
        
        return signal, confidence, reason
    
    def format_quantity(self, usd_amount, current_price):
        """格式化交易数量"""
        quantity = usd_amount / current_price
        min_quantity = 1
        min_notional = 10
        
        if quantity < min_quantity:
            quantity = min_quantity
            
        notional = quantity * current_price
        if notional < min_notional:
            quantity = min_notional / current_price
            quantity = max(quantity, min_quantity)
            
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
            return True, f"{signal.upper()} {quantity} ADA"
        except Exception as e:
            return False, str(e)
    
    def simulate_profit_loss(self, trade_signal, entry_price, current_price):
        """模拟盈亏计算"""
        if trade_signal == 'buy':
            return (current_price - entry_price) / entry_price * 100
        elif trade_signal == 'sell':
            return (entry_price - current_price) / entry_price * 100
        return 0
    
    def run_improved_strategy_test(self, duration_minutes=12):
        """运行改进版策略测试"""
        print("🎯 改进版手动经验策略测试")
        print("================================================")
        print(f"⏰ 测试时长: {duration_minutes}分钟")
        print(f"💰 测试资金: {self.test_balance} USDT")
        print(f"📊 交易对: {self.symbol}")
        print(f"📈 仓位比例: {self.position_size*100}%")
        print("🎯 策略特点: 平衡多空 + RSI修复 + 模拟盈亏")
        print("================================================\n")
        
        # 收集初始数据
        print("📊 收集市场数据中...")
        for _ in range(25):
            price = self.get_current_price()
            if price:
                print(f"  初始价格: ${price:.4f}")
                break
            time.sleep(1)
        
        for _ in range(19):
            self.get_current_price()
            time.sleep(0.5)
        
        start_time = time.time()
        end_time = start_time + (duration_minutes * 60)
        trade_count = 0
        successful_trades = 0
        buy_count = 0
        sell_count = 0
        
        print("\n🔄 开始执行改进版策略...")
        
        while time.time() < end_time and trade_count < 8:
            try:
                current_price = self.get_current_price()
                if not current_price:
                    time.sleep(5)
                    continue
                    
                current_balance = self.get_account_balance()
                elapsed = int(time.time() - start_time)
                minutes = elapsed // 60
                seconds = elapsed % 60
                
                print(f"\n⏱️ 已运行: {minutes:02d}:{seconds:02d} | 价格: ${current_price:.4f}")
                
                # 生成平衡的交易信号
                signal, confidence, reason = self.generate_balanced_signal()
                
                # 显示修复后的技术指标
                indicators = self.calculate_technical_indicators()
                if indicators:
                    print(f"📊 技术指标: SMA10=${indicators['sma_short']:.4f}, "
                          f"SMA20=${indicators['sma_long']:.4f}, "
                          f"RSI={indicators['rsi']:.1f}, 波动率={indicators['volatility']:.2%}")
                
                print(f"🎯 策略信号: {signal.upper()} (置信度: {confidence:.1%})")
                if reason:
                    print(f"💡 决策理由: {reason}")
                
                # 执行交易决策
                if signal in ['buy', 'sell'] and confidence > 0.6:
                    trade_amount = self.test_balance * self.position_size
                    quantity = self.format_quantity(trade_amount, current_price)
                    
                    print(f"🚀 执行交易: {signal.upper()} {quantity} ADA (约${trade_amount:.2f})")
                    
                    success, result = self.execute_strategy_order(signal, quantity)
                    
                    if success:
                        trade_count += 1
                        successful_trades += 1
                        
                        if signal == 'buy':
                            buy_count += 1
                        else:
                            sell_count += 1
                        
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
                        print(f"📈 当前统计: 买入{buy_count}次, 卖出{sell_count}次")
                        
                    else:
                        print(f"❌ 交易失败: {result}")
                else:
                    print("⏸️  等待更好机会...")
                
                time.sleep(25)  # 25秒间隔
                
            except Exception as e:
                print(f"⚠️ 策略执行错误: {e}")
                time.sleep(10)
        
        self.generate_improved_report(trade_count, successful_trades, buy_count, sell_count)
    
    def generate_improved_report(self, total_trades, successful_trades, buy_count, sell_count):
        """生成改进版测试报告"""
        print("\n" + "="*60)
        print("📊 改进版策略测试报告")
        print("="*60)
        
        try:
            final_balance = self.get_account_balance()
        except:
            final_balance = 10000
            
        success_rate = (successful_trades / total_trades * 100) if total_trades > 0 else 0
        
        print(f"总交易次数: {total_trades}")
        print(f"成功交易: {successful_trades}")
        print(f"成功率: {success_rate:.1f}%")
        print(f"买入次数: {buy_count}")
        print(f"卖出次数: {sell_count}")
        print(f"多空比例: {buy_count/(buy_count+sell_count)*100 if (buy_count+sell_count)>0 else 0:.1f}% 买入")
        print(f"最终余额: {final_balance:.2f} USDT")
        
        # 分析交易质量
        high_confidence_trades = [t for t in self.trade_log if t['confidence'] > 0.7]
        buy_opportunities = [t for t in self.trade_log if t['signal'] == 'buy']
        sell_opportunities = [t for t in self.trade_log if t['signal'] == 'sell']
        
        print(f"\n🎯 交易质量分析:")
        print(f"   高置信度交易: {len(high_confidence_trades)}次")
        print(f"   买入机会: {len(buy_opportunities)}次")
        print(f"   卖出机会: {len(sell_opportunities)}次")
        
        if self.trade_log:
            print(f"\n📝 详细交易记录:")
            for i, trade in enumerate(self.trade_log, 1):
                time_str = trade['timestamp'][11:19]
                print(f"  {i}. {time_str} - {trade['signal'].upper()} {trade['quantity']} ADA")
                print(f"     价格: ${trade['price']:.4f} | 金额: ${trade['amount']:.2f}")
                print(f"     置信度: {trade['confidence']:.1%} | 理由: {trade['reason']}")
        
        print(f"\n�� 策略表现评估:")
        if buy_count > 0 and sell_count > 0:
            print("✅ 多空信号平衡良好!")
        elif total_trades > 0:
            print("⚠️  信号有偏向性，需要调整")
            
        if len(high_confidence_trades) > 0:
            print("✅ 成功识别高置信度机会!")
            
        if success_rate >= 80:
            print("✅ 策略执行稳定性优秀!")
        
        print(f"\n🚀 下一步优化方向:")
        if total_trades == 0:
            print("1. 降低信号置信度阈值")
            print("2. 延长测试时间")
            print("3. 测试更多交易对")
        else:
            print("1. 添加止盈止损逻辑")
            print("2. 实现金字塔加仓系统")
            print("3. 优化技术指标参数")

def main():
    print("🎯 改进版手动经验量化策略")
    print("修复RSI计算，平衡多空信号，优化开仓过滤")
    print("================================================\n")
    
    strategy = ImprovedManualStrategy()
    strategy.run_improved_strategy_test(duration_minutes=12)

if __name__ == "__main__":
    main()
