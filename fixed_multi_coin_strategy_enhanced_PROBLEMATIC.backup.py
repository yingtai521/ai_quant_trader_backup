#!/usr/bin/env python3
"""
🎯 智能多币种量化策略 - 修复版
基于当前市场状况优化的策略
"""

import time
from typing import Dict, Any
import time
import time
from typing import Dict, Any
import requests
import time
from typing import Dict, Any
import os
from binance.client import time
from typing import Dict, Any
import Client
import time
from typing import Dict, Any
import numpy as np


class OrderBookScoringSystem:
    """盘口评分系统"""
    
    def __init__(self, exchange):
        self.exchange = exchange
        self.score_weights = {
            'spread': 0.3,      # 价差权重 30%
            'depth': 0.25,      # 深度权重 25%
            'imbalance': 0.25,  # 不平衡权重 25%
            'momentum': 0.2     # 动量权重 20%
        }
    
    def get_market_state(self, symbol_data):
        
        # 初始化智能盘口过滤器
        self.orderbook_filter = IntelligentOpeningFilter(self.exchange)
        """判断当前市场状态"""
        volatility = symbol_data.get('volatility', 0)
        trend_strength = abs(symbol_data.get('trend_strength', 0))
        
        if volatility > 0.05:  # 高波动
            return 'high_volatility'
        elif trend_strength > 0.003:  # 强趋势
            return 'trending'
        elif volatility < 0.01:  # 低波动
            return 'low_volatility'
        else:
            return 'ranging'
    
    def calculate_spread_score(self, order_book):
        """计算价差分数"""
        try:
            if not order_book or 'bids' not in order_book or 'asks' not in order_book:
                return 0.5
                
            bid_price = order_book['bids'][0][0] if order_book['bids'] else 0
            ask_price = order_book['asks'][0][0] if order_book['asks'] else 0
            
            if bid_price == 0 or ask_price == 0:
                return 0.5
                
            mid_price = (bid_price + ask_price) / 2
            spread = (ask_price - bid_price) / mid_price
            
            # 价差越小分数越高
            if spread <= 0.0001:  # 0.01%
                return 1.0
            elif spread <= 0.0005:  # 0.05%
                return 0.8
            elif spread <= 0.001:   # 0.1%
                return 0.6
            elif spread <= 0.002:   # 0.2%
                return 0.4
            else:
                return 0.2
        except Exception as e:
            print(f"计算价差分数错误: {e}")
            return 0.5
    
    def calculate_depth_score(self, order_book):
        """计算深度分数"""
        try:
            if not order_book or 'bids' not in order_book or 'asks' not in order_book:
                return 0.5
                
            # 计算前5档的买卖深度
            bid_depth = sum([bid[1] * bid[0] for bid in order_book['bids'][:5]])
            ask_depth = sum([ask[1] * ask[0] for ask in order_book['asks'][:5]])
            total_depth = bid_depth + ask_depth
            
            # 深度越大分数越高
            if total_depth >= 50000:  # $50k+
                return 1.0
            elif total_depth >= 20000:  # $20k+
                return 0.8
            elif total_depth >= 10000:  # $10k+
                return 0.6
            elif total_depth >= 5000:   # $5k+
                return 0.4
            else:
                return 0.2
        except Exception as e:
            print(f"计算深度分数错误: {e}")
            return 0.5
    
    def calculate_imbalance_score(self, order_book):
        """计算买卖不平衡分数"""
        try:
            if not order_book or 'bids' not in order_book or 'asks' not in order_book:
                return 0.5
                
            bid_volume = sum([bid[1] for bid in order_book['bids'][:3]])
            ask_volume = sum([ask[1] for ask in order_book['asks'][:3]])
            
            if bid_volume + ask_volume == 0:
                return 0.5
                
            imbalance = (bid_volume - ask_volume) / (bid_volume + ask_volume)
            
            # 适度的不平衡有利于趋势
            abs_imbalance = abs(imbalance)
            if abs_imbalance <= 0.1:    # 平衡
                return 0.8
            elif abs_imbalance <= 0.3:  # 适度不平衡
                return 1.0
            elif abs_imbalance <= 0.5:  # 较大不平衡
                return 0.6
            else:                       # 极度不平衡
                return 0.3
        except Exception as e:
            print(f"计算不平衡分数错误: {e}")
            return 0.5
    
    def get_overall_score(self, symbol, symbol_data):
        """获取总体盘口评分"""
        try:
            # 获取实时盘口数据
            order_book = self.exchange.fetch_order_book(symbol, 20)
            
            # 计算各维度分数
            spread_score = self.calculate_spread_score(order_book)
            depth_score = self.calculate_depth_score(order_book)
            imbalance_score = self.calculate_imbalance_score(order_book)
            
            # 动量分数暂时设为中性
            momentum_score = 0.6
            
            # 加权总分
            total_score = (
                spread_score * self.score_weights['spread'] +
                depth_score * self.score_weights['depth'] +
                imbalance_score * self.score_weights['imbalance'] +
                momentum_score * self.score_weights['momentum']
            )
            
            market_state = self.get_market_state(symbol_data)
            
            print(f"📊 {symbol} 盘口评分: {total_score:.2f} "
                  f"(价差: {spread_score:.2f}, 深度: {depth_score:.2f}, "
                  f"不平衡: {imbalance_score:.2f}, 市场状态: {market_state})")
            
            return {
                'total_score': total_score,
                'breakdown': {
                    'spread': spread_score,
                    'depth': depth_score,
                    'imbalance': imbalance_score,
                    'momentum': momentum_score
                },
                'market_state': market_state
            }
            
        except Exception as e:
            print(f"盘口评分错误 {symbol}: {e}")
            return {'total_score': 0.6, 'breakdown': {}, 'market_state': 'unknown'}


class IntelligentOpeningFilter:
    """智能开仓过滤器"""
    
    def __init__(self, exchange):
        self.ob_scoring = OrderBookScoringSystem(exchange)
        
        # 评分阈值 - 根据市场状态动态调整
        self.score_requirements = {
            'high_volatility': 0.5,   # 高波动市场要求较低
            'low_volatility': 0.7,    # 低波动市场要求较高
            'trending': 0.4,          # 趋势市场要求最低
            'ranging': 0.75,          # 震荡市场要求最高
            'unknown': 0.6            # 默认要求
        }
        
        # 原始阈值备份
        self.original_confidence_threshold = None
        self.original_volatility_threshold = None
    
    def set_original_thresholds(self, confidence_threshold, volatility_threshold):
        """设置原始阈值"""
        self.original_confidence_threshold = confidence_threshold
        self.original_volatility_threshold = volatility_threshold
    
    def should_open_position(self, symbol, symbol_data, original_signal):
        """智能判断是否应该开仓"""
        # 1. 获取盘口评分
        ob_score_result = self.ob_scoring.get_overall_score(symbol, symbol_data)
        total_score = ob_score_result['total_score']
        market_state = ob_score_result['market_state']
        
        # 2. 获取动态阈值
        required_score = self.score_requirements.get(market_state, 0.6)
        
        # 3. 评分制决策逻辑
        if total_score >= required_score + 0.1:
            # 盘口条件优秀：可以放宽其他条件
            adjusted_confidence_threshold = max(0.30, self.original_confidence_threshold - 0.08)
            adjusted_volatility_threshold = max(0.005, self.original_volatility_threshold - 0.01)
            
            print(f"✅ 盘口优秀 {symbol}: 分数{total_score:.2f}, 放宽条件 "
                  f"(置信度{self.original_confidence_threshold:.2f}→{adjusted_confidence_threshold:.2f}, "
                  f"波动率{self.original_volatility_threshold:.3f}%→{adjusted_volatility_threshold:.3f}%)")
            
        elif total_score >= required_score:
            # 盘口条件良好：稍微放宽条件
            adjusted_confidence_threshold = max(0.35, self.original_confidence_threshold - 0.04)
            adjusted_volatility_threshold = max(0.008, self.original_volatility_threshold - 0.005)
            
            print(f"⚠️ 盘口良好 {symbol}: 分数{total_score:.2f}, 稍微放宽条件")
            
        elif total_score >= required_score - 0.15:
            # 盘口条件一般：保持原条件
            adjusted_confidence_threshold = self.original_confidence_threshold
            adjusted_volatility_threshold = self.original_volatility_threshold
            
            print(f"⚠️ 盘口一般 {symbol}: 分数{total_score:.2f}, 保持原条件")
            
        else:
            # 盘口条件差：拒绝开仓
            print(f"❌ 盘口差 {symbol}: 分数{total_score:.2f}, 拒绝开仓")
            return False
        
        # 4. 应用调整后的条件检查
        signal_confidence = original_signal.get('confidence', 0)
        signal_volatility = original_signal.get('volatility', 0)
        
        if (signal_confidence >= adjusted_confidence_threshold and
            signal_volatility >= adjusted_volatility_threshold):
            
            print(f"🎯 符合开仓条件 {symbol}: "
                  f"置信度{signal_confidence:.2f}>=阈值{adjusted_confidence_threshold:.2f}, "
                  f"波动率{signal_volatility:.3f}%>=阈值{adjusted_volatility_threshold:.3f}%")
            return True
        
        print(f"❌ 技术指标不满足 {symbol}: "
              f"置信度{signal_confidence:.2f}<阈值{adjusted_confidence_threshold:.2f} 或 "
              f"波动率{signal_volatility:.3f}%<阈值{adjusted_volatility_threshold:.3f}%")
        return False

class FixedMultiCoinStrategyEnhanced:
    def __init__(self):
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
                print("📊 波动率: {:.2f}% | 布林带宽度: {:.2f}% | 位置: {:.2f}".format(volatility, bb["bandwidth"], bb["position"]))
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
        print("  {}. {} | {} | {} {} {}".format(i, trade["time"], trade["symbol"], action_icon, trade["action"].upper(), trade["size"]))
                print("     价格: ${:.4f} | 置信度: {:.1%}".format(trade["price"], trade["confidence"]))
                print("     理由: {}".format(trade["reason"]))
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

    # ==================== 横盘退出机制 ====================
    def check_consolidation_exit(self, symbol, current_price, current_time):
        """
        横盘退出机制: 
        - 加仓2次后，浮盈状态下横盘1小时退出
        - 触发再次加仓则1小时计时重置
        - 最多加仓5次，之后触发3%追踪止盈
        """
        if symbol not in self.positions or not self.positions[symbol]:
            return False
        
        position = self.positions[symbol][0]
        add_count = getattr(position, 'add_count', 0)
        
        # 加仓2次后才检查横盘退出
        if add_count < 2:
            return False
        
        # 检查浮盈状态
        if current_price <= position.entry_price:
            return False
        
        # 初始化计时器
        if symbol not in getattr(self, 'consolidation_timers', {}):
            self.consolidation_timers = getattr(self, 'consolidation_timers', {})
            self.consolidation_timers[symbol] = current_time
            return False
        
        # 检查是否达到1小时
        time_diff = current_time - self.consolidation_timers[symbol]
        if time_diff >= 3600:  # 1小时
            print(f"横盘退出触发: {symbol}, 加仓次数: {add_count}, 持仓时间: {time_diff}秒")
            return True
        
        return False

    def update_consolidation_timer(self, symbol, current_time):
        """加仓时重置横盘计时器"""
        if not hasattr(self, 'consolidation_timers'):
            self.consolidation_timers = {}
        self.consolidation_timers[symbol] = current_time
        print(f"横盘计时器重置: {symbol}, 时间: {current_time}")


if __name__ == "__main__":
    strategy = SmartMultiCoinStrategy()
    strategy.run_multi_coin_test()
