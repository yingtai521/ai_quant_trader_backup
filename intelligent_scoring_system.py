#!/usr/bin/env python3
"""
🎯 智能评分开仓系统
基于您的思路：评分制 + 权重调整 + 动态阈值
"""

import time
import requests
import os
from binance.client import Client
import numpy as np

class IntelligentScoringSystem:
    def __init__(self):
        self.api_key = os.getenv('BINANCE_API_KEY', '')
        self.api_secret = os.getenv('BINANCE_API_SECRET', '')
        self.client = Client(self.api_key, self.api_secret, testnet=True)
        
        # 评分系统参数
        self.base_confidence_threshold = 0.40  # 基础置信度阈值
        self.scoring_weights = {
            'technical': 0.4,      # 技术指标权重
            'orderbook': 0.3,      # 盘口信息权重  
            'volatility': 0.2,     # 波动率权重
            'trend': 0.1           # 趋势权重
        }
        
        self.symbols = ['ADAUSDT', 'AVAXUSDT', 'LINKUSDT', 'SOLUSDT']
        self.test_duration = 300  # 5分钟测试

    def get_order_book_analysis(self, symbol):
        """分析盘口信息 - 关键改进"""
        try:
            order_book = self.client.get_order_book(symbol=symbol, limit=10)
            bids = order_book['bids']  # 买盘
            asks = order_book['asks']  # 卖盘
            
            # 计算买卖盘压力
            bid_volume = sum(float(bid[1]) for bid in bids)  # 买盘总数量
            ask_volume = sum(float(ask[1]) for ask in asks)  # 卖盘总数量
            
            # 计算价格深度
            bid_depth = sum(float(bid[0]) * float(bid[1]) for bid in bids)  # 买盘总金额
            ask_depth = sum(float(ask[0]) * float(ask[1]) for ask in asks)  # 卖盘总金额
            
            # 盘口评分 (0-1)
            if bid_volume + ask_volume > 0:
                pressure_score = bid_volume / (bid_volume + ask_volume)  # 买盘压力
                depth_score = min(bid_depth / (bid_depth + ask_depth) if (bid_depth + ask_depth) > 0 else 0.5, 1.0)
            else:
                pressure_score = 0.5
                depth_score = 0.5
            
            # 综合盘口评分
            orderbook_score = (pressure_score * 0.6 + depth_score * 0.4)
            
            return {
                'pressure_score': pressure_score,
                'depth_score': depth_score, 
                'orderbook_score': orderbook_score,
                'bid_volume': bid_volume,
                'ask_volume': ask_volume
            }
            
        except Exception as e:
            print(f"盘口分析错误: {e}")
            return {'pressure_score': 0.5, 'depth_score': 0.5, 'orderbook_score': 0.5}

    def calculate_technical_score(self, prices):
        """计算技术指标评分"""
        if len(prices) < 10:
            return 0.5
            
        # 简单移动平均策略
        short_window = 5
        long_window = 10
        
        if len(prices) >= long_window:
            short_ma = sum(prices[-short_window:]) / short_window
            long_ma = sum(prices[-long_window:]) / long_window
            
            # 技术评分: 短期均线 vs 长期均线
            if short_ma > long_ma:
                tech_score = 0.5 + min((short_ma - long_ma) / long_ma * 10, 0.3)
            else:
                tech_score = 0.5 - min((long_ma - short_ma) / long_ma * 10, 0.3)
                
            return max(0.1, min(0.9, tech_score))
        else:
            return 0.5

    def calculate_volatility_score(self, prices):
        """计算波动率评分"""
        if len(prices) < 5:
            return 0.5
            
        price_changes = []
        for i in range(1, len(prices)):
            change = abs((prices[i] - prices[i-1]) / prices[i-1])
            price_changes.append(change)
        
        volatility = sum(price_changes) / len(price_changes) if price_changes else 0
        
        # 波动率评分: 适中的波动率最好
        if volatility < 0.001:  # 0.1%以下波动太低
            vol_score = 0.3
        elif volatility < 0.005:  # 0.5%以下适中
            vol_score = 0.7  
        elif volatility < 0.01:   # 1%以下较高
            vol_score = 0.5
        else:                    # 1%以上太高
            vol_score = 0.2
            
        return vol_score

    def intelligent_scoring_signal(self, symbol, prices):
        """智能评分信号生成 - 核心算法"""
        if len(prices) < 10:
            return 'hold', 0.5, "数据不足"
        
        # 获取各维度评分
        orderbook_analysis = self.get_order_book_analysis(symbol)
        technical_score = self.calculate_technical_score(prices)
        volatility_score = self.calculate_volatility_score(prices)
        
        # 趋势评分 (简单版本)
        current_price = prices[-1]
        avg_price = sum(prices[-10:]) / 10
        if current_price > avg_price:
            trend_score = 0.6
        else:
            trend_score = 0.4
        
        # 综合评分计算
        composite_score = (
            technical_score * self.scoring_weights['technical'] +
            orderbook_analysis['orderbook_score'] * self.scoring_weights['orderbook'] + 
            volatility_score * self.scoring_weights['volatility'] +
            trend_score * self.scoring_weights['trend']
        )
        
        # 动态决策
        final_confidence = composite_score
        current_price = prices[-1]
        avg_price_5 = sum(prices[-5:]) / 5 if len(prices) >= 5 else current_price
        
        # 决策逻辑
        if composite_score > 0.6:  # 高分情况
            if current_price > avg_price_5 and orderbook_analysis['pressure_score'] > 0.6:
                signal = 'buy'
                reason = f"综合评分高({composite_score:.2f}), 买盘压力强"
            elif current_price < avg_price_5 and orderbook_analysis['pressure_score'] < 0.4:
                signal = 'sell' 
                reason = f"综合评分高({composite_score:.2f}), 卖盘压力强"
            else:
                signal = 'hold'
                reason = f"评分高但盘口不明({composite_score:.2f})"
                
        elif composite_score > 0.45:  # 中等分数
            signal = 'hold'
            reason = f"中等评分({composite_score:.2f}), 等待更好机会"
        else:  # 低分
            signal = 'hold'
            reason = f"评分过低({composite_score:.2f})"
        
        # 调试信息
        debug_info = f"技术:{technical_score:.2f} 盘口:{orderbook_analysis['orderbook_score']:.2f} 波动:{volatility_score:.2f} 趋势:{trend_score:.2f}"
        
        return signal, final_confidence, f"{reason} | {debug_info}"

    def test_intelligent_system(self, symbol):
        """测试智能系统"""
        print(f"\n🎯 测试 {symbol} - 智能评分系统")
        print("=" * 50)
        
        prices = []
        trades = 0
        start_time = time.time()
        
        while time.time() - start_time < self.test_duration:
            try:
                # 获取价格
                ticker = self.client.get_symbol_ticker(symbol=symbol)
                price = float(ticker['price'])
                prices.append(price)
                
                # 保持数据长度
                if len(prices) > 20:
                    prices.pop(0)
                
                # 生成智能信号
                signal, confidence, reason = self.intelligent_scoring_signal(symbol, prices)
                
                # 显示状态
                elapsed = int(time.time() - start_time)
                print(f"⏱️ {elapsed}s | 价格: ${price:.4f}")
                print(f"📊 信号: {signal} | 置信度: {confidence:.2f}")
                print(f"💡 {reason}")
                
                # 执行交易 (降低阈值到0.5以增加交易机会)
                if signal in ['buy', 'sell'] and confidence > 0.5:
                    trades += 1
                    print(f"🚀 执行 {signal.upper()}! (交易 #{trades})")
                    print()
                else:
                    print("⏸️ 等待...")
                    print()
                
                time.sleep(15)  # 15秒检查一次
                
            except Exception as e:
                print(f"❌ 错误: {e}")
                time.sleep(5)
        
        print(f"📊 {symbol} 完成: {trades} 次交易")
        return trades

    def run_intelligent_test(self):
        """运行智能系统测试"""
        print("🧠 智能评分开仓系统测试")
        print("=" * 50)
        print("特点: 评分制 + 权重调整 + 盘口分析")
        print(f"币种: {', '.join(self.symbols)}")
        print(f"权重: 技术{self.scoring_weights['technical']} 盘口{self.scoring_weights['orderbook']} 波动{self.scoring_weights['volatility']} 趋势{self.scoring_weights['trend']}")
        print("=" * 50)
        print()
        
        total_trades = 0
        
        for symbol in self.symbols:
            trades = self.test_intelligent_system(symbol)
            total_trades += trades
            
            if symbol != self.symbols[-1]:
                print("⏳ 等待3秒...")
                time.sleep(3)
        
        # 最终报告
        print("\n" + "=" * 50)
        print("📊 智能系统最终报告")
        print("=" * 50)
        print(f"总交易次数: {total_trades}")
        print(f"平均每币种: {total_trades/len(self.symbols):.1f} 次")
        
        if total_trades > 2:
            print("✅ 智能系统工作良好!")
        elif total_trades > 0:
            print("🟡 智能系统有交易产生")
        else:
            print("🔴 需要调整评分参数")
        
        print("\n🎯 下一步优化:")
        print("1. 调整评分权重")
        print("2. 优化盘口分析算法") 
        print("3. 添加更多技术指标")

if __name__ == "__main__":
    system = IntelligentScoringSystem()
    system.run_intelligent_test()
