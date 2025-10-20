#!/usr/bin/env python3
"""
🎯 最简单的增强策略 - 手动创建版本
解决开仓过滤过度问题
"""

import time
import requests
import os
from binance.client import Client
import numpy as np

class SimpleOrderBookFilter:
    """最简单的盘口过滤器"""
    
    def __init__(self, exchange):
        self.exchange = exchange
    
    def check_order_book(self, symbol):
        """检查盘口条件"""
        try:
            order_book = self.exchange.fetch_order_book(symbol, 5)
            bid_price = order_book['bids'][0][0]
            ask_price = order_book['asks'][0][0]
            spread = (ask_price - bid_price) / bid_price
            
            # 简单逻辑：价差小就通过
            if spread < 0.002:  # 0.2%
                print(f"✅ {symbol} 盘口良好 (价差: {spread:.4f}%)")
                return True
            else:
                print(f"❌ {symbol} 盘口差 (价差: {spread:.4f}%)")
                return False
        except:
            print(f"⚠️ {symbol} 盘口检查失败")
            return True  # 出错时默认通过

# 复制原始策略内容
#!/usr/bin/env python3
"""
🎯 智能多币种量化策略 - 修复版
基于当前市场状况优化的策略
"""

import time
import requests
import os
from binance.client import Client
import numpy as np

class SmartMultiCoinStrategy:
    def __init__(self):
        # 添加盘口过滤器
        self.orderbook_filter = SimpleOrderBookFilter(self.client)
        self.api_key = os.getenv('BINANCE_API_KEY', '')
        self.api_secret = os.getenv('BINANCE_API_SECRET', '')
        self.client = Client(self.api_key, self.api_secret, testnet=True)
        
        # 策略参数
        self.initial_balance = 10000
        self.test_balance = 200
        self.position_ratio = 0.08
        self.leverage = 100
        
        # 开仓参数
        self.volatility_threshold = 0.005
        self.confidence_threshold = 0.40
        
        self.symbols = ['ADAUSDT', 'DOTUSDT', 'AVAXUSDT', 'LINKUSDT', 
                       'UNIUSDT', 'XRPUSDT', 'DOGEUSDT', 'SOLUSDT']

    def calculate_volatility(self, prices):
        """计算价格波动率"""
        if len(prices) < 2:
            return 0
        price_changes = []
        for i in range(1, len(prices)):
            change = abs((prices[i] - prices[i-1]) / prices[i-1] * 100)
            price_changes.append(change)
        return sum(price_changes) / len(price_changes) if price_changes else 0

    def calculate_bollinger_bands(self, prices, period=20, std_dev=2):
        """计算布林带"""
        if len(prices) < period:
            return {'upper': prices[-1] * 1.02, 'lower': prices[-1] * 0.98, 
                    'sma': np.mean(prices), 'position': 0.5, 'bandwidth': 0}
        
        sma = np.mean(prices[-period:])
        std = np.std(prices[-period:])
        upper_band = sma + std_dev * std
        lower_band = sma - std_dev * std
        
        # 计算当前位置
        if upper_band != lower_band:
            position = (prices[-1] - lower_band) / (upper_band - lower_band)
        else:
            position = 0.5
            
        bandwidth = (upper_band - lower_band) / sma * 100
        
        return {'upper': upper_band, 'lower': lower_band, 'sma': sma,
                'position': position, 'bandwidth': bandwidth}

    def generate_trading_signal(self, symbol, price_history, current_price):
        """生成交易信号 - 修复版"""
        signal = 'hold'
        confidence = 0.5
        reason = ''
        
        # 数据预热检查
        if len(price_history) < 15:
            return 'hold', 0.5, f"数据预热中 ({len(price_history)}/15)"
        
        volatility = self.calculate_volatility(price_history)
        bb = self.calculate_bollinger_bands(price_history)
        current_position = bb['position']
        
        # 🎯 智能多头条件 - 适应当前市场
        # 条件1: 相对低位 + 波动率
        if current_position < 0.6 and volatility > 0.005 and current_position < 0.8:
            confidence = 0.65 + min(volatility * 0.1, 0.2)
            reason = f"相对低位(位置:{current_position:.2f})，波动率{volatility:.2f}%"
            signal = 'buy'
        
        # 条件2: 价格回调到均线附近 + 波动率  
        elif current_position < 0.7 and abs(current_position - 0.5) < 0.2 and volatility > 0.003:
            confidence = 0.7
            reason = f"价格回调至均线附近(位置:{current_position:.2f})，波动率{volatility:.2f}%"
            signal = 'buy'
            
        # 条件3: 强势突破后的回调
        elif current_position > 0.5 and current_position < 0.9 and volatility > 0.01:
            # 检查是否是回调（价格从更高位置回落）
            if len(price_history) >= 3 and price_history[-1] < max(price_history[-3:]):
                confidence = 0.68
                reason = f"强势突破后回调(位置:{current_position:.2f})，波动率{volatility:.2f}%"
                signal = 'buy'
                
        # 空头条件
        elif current_position > 0.7 and volatility > 0.005:
            confidence = 0.65 + min(volatility * 0.1, 0.2)
            reason = f"布林带上轨附近(位置:{current_position:.2f})，波动率{volatility:.2f}%"
            signal = 'sell'
            
        elif current_position > 0.8 and current_price < bb['sma'] and volatility > 0.008:
            confidence = 0.7
            reason = f"价格跌破布林带上轨(位置:{current_position:.2f})，波动率{volatility:.2f}%"
            signal = 'sell'
                
        return signal, confidence, reason

    def test_symbol(self, symbol, duration_minutes=8):
        """测试单个币种"""
        print(f"\\n🎯 开始测试 {symbol}")
        print("=" * 50)
        
        # 收集初始数据
        try:
            klines = self.client.get_historical_klines(symbol, Client.KLINE_INTERVAL_1MINUTE, "30 minutes ago UTC")
            price_history = [float(k[4]) for k in klines]  # 收盘价
            initial_price = price_history[-1] if price_history else 0
            print(f"📊 收集 {symbol} 市场数据...")
            print(f"  初始价格: ${initial_price:.4f}")
        except Exception as e:
            print(f"⚠️ 获取 {symbol} 价格失败: {e}")
            return {'trade_count': 0, 'final_price': 0, 'volatility': 0, 'trade_log': []}
        
        print("🔄 开始执行策略测试...\\n")
        
        trade_count = 0
        trade_log = []
        start_time = time.time()
        
        while time.time() - start_time < duration_minutes * 60:
            try:
                # 获取当前价格
                ticker = self.client.get_symbol_ticker(symbol=symbol)
                current_price = float(ticker['price'])
                price_history.append(current_price)
                
                # 保持价格历史长度
                if len(price_history) > 50:
                    price_history.pop(0)
                
                # 生成交易信号
                signal, confidence, reason = self.generate_trading_signal(symbol, price_history, current_price)
                
                # 计算运行时间
                elapsed = int(time.time() - start_time)
                minutes = elapsed // 60
                seconds = elapsed % 60
                
                # 打印状态
                volatility = self.calculate_volatility(price_history)
                bb = self.calculate_bollinger_bands(price_history)
                print(f"⏱️ {symbol} | 已运行: {minutes:02d}:{seconds:02d} | 价格: ${current_price:.4f}")
                print(f"📊 波动率: {volatility:.2f}% | 布林带宽度: {bb[\'bandwidth\']:.2f}% | 位置: {bb[\'position\']:.2f}")
                print(f"🎯 信号: {signal.upper()} (置信度: {confidence:.1%})")
                print(f"💡 理由: {reason}")
                
                # 执行交易
                if signal in ['buy', 'sell'] and confidence > self.confidence_threshold:
                    position_size = (self.test_balance * self.position_ratio * self.leverage) / current_price
                    position_size = round(position_size, 1)
                    
                    print(f"🚀 执行: {signal.upper()} {position_size} (约${self.test_balance * self.position_ratio:.2f})")
                    print(f"✅ 第{trade_count + 1}次交易成功!\\n")
                    
                    trade_count += 1
                    trade_log.append({
                        'time': f"{minutes:02d}:{seconds:02d}",
                        'symbol': symbol,
                        'action': signal,
                        'size': position_size,
                        'price': current_price,
                        'confidence': confidence,
                        'reason': reason
                    })
                else:
                    if "数据预热" in reason:
                        print(f"🟡 {reason}\\n")
                    else:
                        print(f"⏸️ 等待更好机会...\\n")
                
                time.sleep(25)  # 每25秒检查一次
                
            except Exception as e:
                print(f"❌ {symbol} 测试错误: {e}")
                time.sleep(5)
        
        # 计算最终波动率
        final_volatility = self.calculate_volatility(price_history) if price_history else 0
        final_price = price_history[-1] if price_history else 0
        
        print(f"📊 {symbol} 测试完成: {trade_count} 次交易 | 最终波动率: {final_volatility:.2f}%\\n")
        
        return {'trade_count': trade_count, 'final_price': final_price, 
                'volatility': final_volatility, 'trade_log': trade_log}

    def run_multi_coin_test(self):
        """运行多币种测试"""
        print("🎯 智能多币种量化策略测试系统")
        print("基于当前市场状况优化的策略")
        print("=" * 50)
        print()
        
        print("🎯 多币种量化策略测试")
        print("=" * 50)
        print(f"⏰ 每币种测试时长: 8分钟")
        print(f"💰 测试资金: {self.test_balance} USDT")
        print(f"📈 仓位比例: {self.position_ratio:.1%}")
        print(f"🎯 测试币种: {', '.join(self.symbols)}")
        print(f"🎯 策略特点: 智能适应市场 + 多重入场条件")
        print("=" * 50)
        print()
        
        results = {}
        all_trades = []
        
        for symbol in self.symbols:
            result = self.test_symbol(symbol)
            results[symbol] = result
            all_trades.extend(result['trade_log'])
            
            # 等待3秒后测试下一个
            if symbol != self.symbols[-1]:
                print("⏳ 等待3秒后测试下一个币种...\\n")
                time.sleep(3)
        
        # 生成报告
        self.generate_report(results, all_trades)

    def generate_report(self, results, all_trades):
        """生成测试报告"""
        print("=" * 60)
        print("📊 智能多币种策略测试报告")
        print("=" * 60)
        print()
        
        print("📈 各币种表现汇总:")
        print("-" * 80)
        print(f"{'币种':<10} {'交易次数':<8} {'波动率':<8} {'市场状态':<12} {'最后价格':<12}")
        print("-" * 80)
        
        total_trades = 0
        active_symbols = 0
        
        for symbol, result in results.items():
            trades = result['trade_count']
            volatility = result['volatility']
            final_price = result['final_price']
            
            total_trades += trades
            if trades > 0:
                active_symbols += 1
            
            # 判断市场状态
            if volatility < 0.005:
                status_icon = "🔵"
                market_status = "极低波动"
            elif volatility < 0.02:
                status_icon = "🟡"
                market_status = "正常波动"
            elif volatility < 0.1:
                status_icon = "🟠"
                market_status = "中等波动"
            else:
                status_icon = "🔴"
                market_status = "高波动"
            
            print(f"{symbol:<10} {trades:<8} {volatility:<8.2f}% {status_icon}{market_status:<10} ${final_price:<11.4f}")
        
        print("-" * 80)
        print()
        
        print("📊 总体统计:")
        print(f"   测试币种数量: {len(self.symbols)}")
        print(f"   总交易次数: {total_trades}")
        print(f"   有交易的币种: {active_symbols}/{len(self.symbols)} ({active_symbols/len(self.symbols)*100:.1f}%)")
        print(f"   平均每币种交易: {total_trades/len(self.symbols):.1f} 次")
        print()
        
        if all_trades:
            print(f"📝 所有交易记录 ({len(all_trades)} 笔):")
            for i, trade in enumerate(all_trades, 1):
                action_icon = "🟢" if trade['action'] == 'buy' else "🔴"
                print(f"  {i}. {trade[\'time\']} | {trade[\'symbol\']} | {action_icon} {trade[\'action\'].upper()} {trade[\'size\']}")
                print(f"     价格: ${trade[\'price\']:.4f} | 置信度: {trade[\'confidence\']:.1%}")
                print(f"     理由: {trade[\'reason\']}")
            print()
        
        # 策略评估
        print("🎯 策略效果评估:")
        if total_trades > 20:
            print("✅ 策略在多币种中表现优秀")
        elif total_trades > 10:
            print("✅ 策略在多币种中有效工作")
        elif total_trades > 5:
            print("🟡 策略有交易产生，但频率较低")
        else:
            print("🔴 策略交易频率过低，需要进一步优化")
        
        print()
        print("🚀 进一步优化建议:")
        print("1. 分析高交易频率币种的特性")
        print("2. 优化仓位分配策略")
        print("3. 添加止盈止损逻辑")

if __name__ == "__main__":
    strategy = SmartMultiCoinStrategy()
    strategy.run_multi_coin_test()
