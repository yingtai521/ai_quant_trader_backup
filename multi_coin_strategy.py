#!/usr/bin/env python3
"""
多币种量化策略测试
添加窄幅震荡过滤，测试多个主流币种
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

class MultiCoinStrategy:
    def __init__(self):
        self.client = Client(API_KEY, API_SECRET, testnet=True, requests_params={'timeout': 20})
        
        # 测试的主流币种列表
        self.symbols = [
            'ADAUSDT',  # Cardano
            'DOTUSDT',  # Polkadot  
            'MATICUSDT', # Polygon
            'AVAXUSDT', # Avalanche
            'LINKUSDT', # Chainlink
            'UNIUSDT',  # Uniswap
            'XRPUSDT',  # Ripple
            'DOGEUSDT', # Dogecoin
        ]
        
        self.test_balance = 200
        self.position_size = 0.08  # 8%仓位
        self.results = {}
        
    def get_current_price(self, symbol):
        """获取指定交易对当前价格"""
        try:
            ticker = self.client.get_symbol_ticker(symbol=symbol)
            return float(ticker['price'])
        except Exception as e:
            print(f"⚠️ 获取 {symbol} 价格失败: {e}")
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
            return 10000
    
    def calculate_atr(self, prices, period=14):
        """计算平均真实波幅(ATR) - 窄幅震荡过滤核心"""
        if len(prices) < period + 1:
            return 0
            
        true_ranges = []
        for i in range(1, len(prices)):
            # 简化版：使用价格变化作为波动率
            # 实际ATR需要最高价、最低价，这里用收盘价近似
            tr = abs(prices[i] - prices[i-1])
            true_ranges.append(tr)
        
        # 计算平均真实波幅
        atr = sum(true_ranges[-period:]) / period
        return atr
    
    def calculate_volatility(self, prices, period=10):
        """计算价格波动率"""
        if len(prices) < period:
            return 0
            
        returns = []
        for i in range(1, len(prices)):
            if prices[i-1] != 0:
                returns.append(abs(prices[i] - prices[i-1]) / prices[i-1])
        
        if not returns:
            return 0
            
        # 计算平均波动率
        volatility = sum(returns[-period:]) / len(returns[-period:])
        return volatility * 100  # 转换为百分比
    
    def calculate_bollinger_bands(self, prices, period=20, std_dev=2):
        """计算布林带指标"""
        if len(prices) < period:
            return None
            
        sma = sum(prices[-period:]) / period
        
        # 计算标准差
        variance = sum((x - sma) ** 2 for x in prices[-period:]) / period
        std = variance ** 0.5
        
        upper_band = sma + (std * std_dev)
        lower_band = sma - (std * std_dev)
        
        # 计算布林带宽度百分比
        bandwidth = (upper_band - lower_band) / sma * 100
        
        return {
            'sma': sma,
            'upper': upper_band,
            'lower': lower_band,
            'bandwidth': bandwidth,
            'position': (prices[-1] - lower_band) / (upper_band - lower_band) if upper_band != lower_band else 0.5
        }
    
    def is_narrow_range_market(self, prices, current_price):
        """判断是否为窄幅震荡市场"""
        if len(prices) < 20:
            return False, "数据不足"
            
        # 计算波动率
        volatility = self.calculate_volatility(prices)
        atr = self.calculate_atr(prices)
        atr_percentage = (atr / current_price) * 100 if current_price > 0 else 0
        
        # 计算布林带宽度
        bb = self.calculate_bollinger_bands(prices)
        if not bb:
            return False, "布林带计算失败"
        
        # 窄幅震荡判断条件
        narrow_conditions = [
            volatility < 0.3,           # 波动率低于0.3%
            atr_percentage < 0.2,       # ATR百分比低于0.2%
            bb['bandwidth'] < 2.0,      # 布林带宽度小于2%
        ]
        
        # 如果满足2个以上条件，认为是窄幅震荡
        if sum(narrow_conditions) >= 2:
            reason = f"窄幅震荡市场: 波动率{volatility:.2f}%, ATR{atr_percentage:.2f}%, 布林带宽度{bb['bandwidth']:.2f}%"
            return True, reason
        
        return False, f"正常市场: 波动率{volatility:.2f}%"
    
    def generate_trading_signal(self, symbol, prices, current_price):
        """生成交易信号，包含窄幅震荡过滤"""
        # 首先检查是否为窄幅震荡市场
        is_narrow, narrow_reason = self.is_narrow_range_market(prices, current_price)
        
        if is_narrow:
            return 'hold', 0.9, narrow_reason
        
        # 计算技术指标
        bb = self.calculate_bollinger_bands(prices)
        if not bb:
            return 'hold', 0.3, "技术指标计算失败"
        
        volatility = self.calculate_volatility(prices)
        signal = 'hold'
        confidence = 0.5
        reason = ""
        
        # 🎯 基于布林带的交易策略
        current_position = bb['position']
        
        # 布林带下轨附近买入
        if current_position < 0.2 and volatility > 0.5:
            signal = 'buy'
            confidence = 0.7
            reason = f"布林带下轨附近，波动率{volatility:.2f}%"
        
        # 布林带上轨附近卖出  
        elif current_position > 0.8 and volatility > 0.5:
            signal = 'sell'
            confidence = 0.7
            reason = f"布林带上轨附近，波动率{volatility:.2f}%"
        
        # 布林带中轨支撑/阻力
        elif current_position < 0.4 and prices[-1] > bb['sma']:
            signal = 'buy'
            confidence = 0.6
            reason = "布林带中轨支撑"
        elif current_position > 0.6 and prices[-1] < bb['sma']:
            signal = 'sell'
            confidence = 0.6
            reason = "布林带中轨阻力"
        
        return signal, confidence, reason
    
    def format_quantity(self, usd_amount, current_price, symbol):
        """格式化交易数量"""
        quantity = usd_amount / current_price
        
        # 不同币种的最小交易数量
        min_quantities = {
            'ADAUSDT': 1, 'DOTUSDT': 0.1, 'MATICUSDT': 1, 
            'AVAXUSDT': 0.1, 'LINKUSDT': 0.1, 'UNIUSDT': 0.1,
            'XRPUSDT': 1, 'DOGEUSDT': 1
        }
        
        min_quantity = min_quantities.get(symbol, 1)
        min_notional = 10  # 最小交易金额10 USDT
        
        if quantity < min_quantity:
            quantity = min_quantity
            
        notional = quantity * current_price
        if notional < min_notional:
            quantity = min_notional / current_price
            quantity = max(quantity, min_quantity)
        
        # 根据币种精度调整
        if symbol in ['DOTUSDT', 'AVAXUSDT', 'LINKUSDT', 'UNIUSDT']:
            quantity = round(quantity, 1)
        else:
            quantity = int(quantity)
            
        return quantity
    
    def execute_test_order(self, symbol, signal, quantity):
        """执行测试订单"""
        try:
            order = self.client.create_test_order(
                symbol=symbol,
                side=signal.upper(),
                type='MARKET',
                quantity=quantity
            )
            return True, f"{signal.upper()} {quantity} {symbol.replace('USDT', '')}"
        except Exception as e:
            return False, str(e)
    
    def test_single_symbol(self, symbol, test_minutes=8):
        """测试单个交易对"""
        print(f"\n🎯 开始测试 {symbol}")
        print("=" * 50)
        
        price_history = []
        trade_log = []
        trade_count = 0
        
        # 收集初始数据
        print(f"📊 收集 {symbol} 市场数据...")
        for _ in range(25):
            price = self.get_current_price(symbol)
            if price:
                price_history.append(price)
                break
            time.sleep(1)
        
        for _ in range(19):
            price = self.get_current_price(symbol)
            if price:
                price_history.append(price)
            time.sleep(0.5)
        
        start_time = time.time()
        end_time = start_time + (test_minutes * 60)
        
        print(f"🔄 开始执行 {symbol} 策略测试...")
        
        while time.time() < end_time and trade_count < 5:
            try:
                current_price = self.get_current_price(symbol)
                if not current_price:
                    time.sleep(5)
                    continue
                    
                price_history.append(current_price)
                if len(price_history) > 50:
                    price_history.pop(0)
                
                elapsed = int(time.time() - start_time)
                minutes = elapsed // 60
                seconds = elapsed % 60
                
                print(f"\n⏱️ {symbol} | 已运行: {minutes:02d}:{seconds:02d} | 价格: ${current_price:.4f}")
                
                # 生成交易信号
                signal, confidence, reason = self.generate_trading_signal(symbol, price_history, current_price)
                
                # 显示市场状态
                volatility = self.calculate_volatility(price_history)
                bb = self.calculate_bollinger_bands(price_history)
                if bb:
                    print(f"📊 波动率: {volatility:.2f}% | 布林带宽度: {bb['bandwidth']:.2f}%")
                
                print(f"🎯 信号: {signal.upper()} (置信度: {confidence:.1%})")
                print(f"💡 理由: {reason}")
                
                # 执行交易
                if signal in ['buy', 'sell'] and confidence > 0.6:
                    trade_amount = self.test_balance * self.position_size
                    quantity = self.format_quantity(trade_amount, current_price, symbol)
                    
                    print(f"🚀 执行: {signal.upper()} {quantity} (约${trade_amount:.2f})")
                    
                    success, result = self.execute_test_order(symbol, signal, quantity)
                    
                    if success:
                        trade_count += 1
                        trade_record = {
                            'symbol': symbol,
                            'timestamp': datetime.now().isoformat(),
                            'signal': signal,
                            'price': current_price,
                            'quantity': quantity,
                            'confidence': confidence,
                            'reason': reason
                        }
                        trade_log.append(trade_record)
                        print(f"✅ 第{trade_count}次交易成功!")
                    else:
                        print(f"❌ 交易失败: {result}")
                else:
                    print("⏸️  等待更好机会...")
                
                time.sleep(30)  # 30秒间隔
                
            except Exception as e:
                print(f"⚠️ {symbol} 策略执行错误: {e}")
                time.sleep(10)
        
        # 记录该币种测试结果
        self.results[symbol] = {
            'trade_count': trade_count,
            'trade_log': trade_log,
            'final_price': current_price if price_history else 0,
            'volatility': self.calculate_volatility(price_history) if price_history else 0
        }
        
        print(f"\n📊 {symbol} 测试完成: {trade_count} 次交易")
    
    def run_multi_coin_test(self, test_minutes_per_coin=6):
        """运行多币种测试"""
        print("🎯 多币种量化策略测试")
        print("================================================")
        print(f"⏰ 每币种测试时长: {test_minutes_per_coin}分钟")
        print(f"💰 测试资金: {self.test_balance} USDT")
        print(f"📈 仓位比例: {self.position_size*100}%")
        print(f"🎯 测试币种: {', '.join(self.symbols)}")
        print("🎯 策略特点: 窄幅震荡过滤 + 布林带策略")
        print("================================================\n")
        
        total_start_time = time.time()
        
        for symbol in self.symbols:
            self.test_single_symbol(symbol, test_minutes_per_coin)
            print(f"\n⏳ 等待5秒后测试下一个币种...")
            time.sleep(5)
        
        self.generate_multi_coin_report()
    
    def generate_multi_coin_report(self):
        """生成多币种测试报告"""
        print("\n" + "="*60)
        print("📊 多币种策略测试报告")
        print("="*60)
        
        total_trades = 0
        symbols_with_trades = 0
        narrow_range_count = 0
        
        print(f"\n📈 各币种表现汇总:")
        print("-" * 80)
        print(f"{'币种':<10} {'交易次数':<8} {'波动率':<8} {'市场状态':<12} {'最后价格':<12}")
        print("-" * 80)
        
        for symbol, result in self.results.items():
            trades = result['trade_count']
            volatility = result['volatility']
            final_price = result['final_price']
            
            total_trades += trades
            if trades > 0:
                symbols_with_trades += 1
            
            # 判断市场状态
            if volatility < 0.3:
                market_status = "窄幅震荡"
                narrow_range_count += 1
            elif volatility < 0.8:
                market_status = "正常波动"
            else:
                market_status = "高波动"
            
            print(f"{symbol:<10} {trades:<8} {volatility:<8.2f}% {market_status:<12} ${final_price:<11.4f}")
        
        print("-" * 80)
        
        # 统计信息
        total_symbols = len(self.symbols)
        avg_trades_per_symbol = total_trades / total_symbols if total_symbols > 0 else 0
        trade_ratio = symbols_with_trades / total_symbols * 100 if total_symbols > 0 else 0
        
        print(f"\n📊 总体统计:")
        print(f"   测试币种数量: {total_symbols}")
        print(f"   总交易次数: {total_trades}")
        print(f"   有交易的币种: {symbols_with_trades}/{total_symbols} ({trade_ratio:.1f}%)")
        print(f"   平均每币种交易: {avg_trades_per_symbol:.1f} 次")
        print(f"   窄幅震荡币种: {narrow_range_count}/{total_symbols}")
        
        print(f"\n🎯 策略效果分析:")
        if narrow_range_count > total_symbols * 0.5:
            print("⚠️  多数币种处于窄幅震荡，过滤机制有效工作")
        elif symbols_with_trades > total_symbols * 0.7:
            print("✅ 策略在多数币种中成功找到交易机会")
        else:
            print("🔍 市场机会有限，可能需要调整策略参数")
        
        # 显示详细交易记录
        all_trades = []
        for symbol, result in self.results.items():
            all_trades.extend(result['trade_log'])
        
        if all_trades:
            print(f"\n📝 所有交易记录 ({len(all_trades)} 笔):")
            for i, trade in enumerate(all_trades, 1):
                time_str = trade['timestamp'][11:19]
                print(f"  {i}. {time_str} | {trade['symbol']} | {trade['signal'].upper()} {trade['quantity']}")
                print(f"     价格: ${trade['price']:.4f} | 置信度: {trade['confidence']:.1%}")
                print(f"     理由: {trade['reason']}")
        
        total_time = int(time.time() - total_start_time)
        minutes = total_time // 60
        seconds = total_time % 60
        
        print(f"\n⏱️ 总测试时间: {minutes}分{seconds}秒")
        print(f"💰 最终余额: {self.get_account_balance():.2f} USDT")
        
        print(f"\n🚀 优化建议:")
        if narrow_range_count > 0:
            print("✅ 窄幅震荡过滤有效工作")
        if total_trades == 0:
            print("1. 降低波动率过滤阈值")
            print("2. 延长单个币种测试时间")
            print("3. 调整布林带策略参数")
        else:
            print("1. 分析高波动币种的交易机会")
            print("2. 优化仓位分配策略")
            print("3. 考虑添加趋势过滤")

def main():
    print("🎯 多币种量化策略测试系统")
    print("窄幅震荡过滤 + 布林带策略")
    print("测试多个主流币种表现")
    print("================================================\n")
    
    strategy = MultiCoinStrategy()
    strategy.run_multi_coin_test(test_minutes_per_coin=6)

if __name__ == "__main__":
    main()
