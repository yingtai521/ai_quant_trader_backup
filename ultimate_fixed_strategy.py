#!/usr/bin/env python3
"""
🎯 终极增强版多币种量化交易策略
✅ 完全修复语法错误 + 智能盘口评分系统
✅ 解决开仓过滤过度问题
✅ 动态调整开仓条件
"""

import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta
import time
from typing import Dict, List, Optional, Tuple
import warnings
warnings.filterwarnings('ignore')

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class UltimateEnhancedStrategy:
    """
    🚀 终极增强版交易策略
    集成智能盘口评分 + 动态开仓条件
    """
    
    def __init__(self):
        # 💰 资金管理参数
        self.initial_balance = 10000
        self.first_position_ratio = 0.005
        self.leverage = 100
        self.max_loss_per_trade = 0.01
        self.stop_loss_amount = 100
        
        # 🎯 加仓机制参数
        self.pyramid_levels = [0.005, 0.01, 0.015, 0.02, 0.025]
        self.add_position_ratio = 0.4
        self.max_pyramid = 5
        
        # �� 止盈机制参数
        self.trailing_stop_levels = {0.03: 0.25, 0.07: 0.30}
        self.consolidation_start_after = 2
        self.consolidation_exit_hours = 1
        
        # 🎯 开仓参数（动态调整）
        self.base_confidence_threshold = 0.40
        self.base_volatility_threshold = 0.0002  # 0.02%
        
        # 盘口质量配置
        self.order_book_conditions = {
            'excellent': {'confidence': 0.32, 'volatility': 0.008},
            'good': {'confidence': 0.36, 'volatility': 0.012},
            'average': {'confidence': 0.40, 'volatility': 0.002},
            'poor': {'confidence': 0.50, 'volatility': 0.001}
        }
        
        # 策略状态
        self.positions = {}
        self.trade_history = []
        self.current_balance = self.initial_balance
        
        logger.info("🚀 终极增强策略初始化完成")

    def calculate_order_book_score(self, order_book_data: Dict) -> float:
        """
        计算盘口质量评分 (0-1)
        """
        try:
            if not order_book_data:
                return 0.0
                
            # 获取买卖盘口
            bids = order_book_data.get('bids', [])
            asks = order_book_data.get('asks', [])
            
            if not bids or not asks:
                return 0.0
            
            # 计算价差
            best_bid = float(bids[0][0])
            best_ask = float(asks[0][0])
            spread = (best_ask - best_bid) / best_bid
            
            # 计算深度（前5档）
            bid_depth = sum(float(bid[1]) for bid in bids[:5])
            ask_depth = sum(float(ask[1]) for ask in asks[:5])
            depth_ratio = min(bid_depth, ask_depth) / max(bid_depth, ask_depth) if max(bid_depth, ask_depth) > 0 else 0
            
            # 计算盘口平衡度
            balance_score = min(depth_ratio, 1.0)
            
            # 价差评分（价差越小分数越高）
            spread_score = max(0, 1 - spread * 1000)  # 价差0.1%得0.9分
            
            # 综合评分
            total_score = (spread_score * 0.6 + balance_score * 0.4)
            
            return round(total_score, 3)
            
        except Exception as e:
            logger.error(f"计算盘口评分错误: {e}")
            return 0.0

    def get_dynamic_thresholds(self, order_book_score: float) -> Tuple[float, float]:
        """
        根据盘口评分动态调整开仓阈值
        """
        if order_book_score >= 0.8:
            # 优秀盘口：放宽条件
            conf = self.order_book_conditions['excellent']['confidence']
            vol = self.order_book_conditions['excellent']['volatility']
        elif order_book_score >= 0.6:
            # 良好盘口：适度放宽
            conf = self.order_book_conditions['good']['confidence']
            vol = self.order_book_conditions['good']['volatility']
        elif order_book_score >= 0.4:
            # 一般盘口：保持原条件
            conf = self.order_book_conditions['average']['confidence']
            vol = self.order_book_conditions['average']['volatility']
        else:
            # 差盘口：严格条件（实际会拒绝开仓）
            conf = self.order_book_conditions['poor']['confidence']
            vol = self.order_book_conditions['poor']['volatility']
            
        logger.info(f"📊 盘口评分: {order_book_score}, 动态阈值 -> 置信度: {conf}, 波动率: {vol*100}%")
        return conf, vol

    def analyze_market_condition(self, df: pd.DataFrame, order_book_data: Dict = None) -> Dict:
        """
        增强版市场条件分析（集成盘口评分）
        """
        try:
            # 计算技术指标
            df = self.calculate_technical_indicators(df)
            
            # 计算盘口评分
            order_book_score = self.calculate_order_book_score(order_book_data)
            
            # 获取动态阈值
            confidence_threshold, volatility_threshold = self.get_dynamic_thresholds(order_book_score)
            
            # 基础信号分析
            signal_strength = self.calculate_signal_strength(df)
            volatility = df['close'].pct_change().std()
            
            # 综合置信度计算
            confidence = signal_strength * 0.7 + (1 - min(volatility * 100, 1)) * 0.3
            
            # 开仓条件判断
            can_open = (confidence >= confidence_threshold and 
                       volatility >= volatility_threshold and
                       order_book_score >= 0.4)  # 盘口评分最低要求
            
            analysis_result = {
                'signal_strength': signal_strength,
                'volatility': volatility,
                'confidence': confidence,
                'order_book_score': order_book_score,
                'can_open_position': can_open,
                'confidence_threshold': confidence_threshold,
                'volatility_threshold': volatility_threshold,
                'reason': f"信号强度: {signal_strength:.3f}, 波动率: {volatility*100:.3f}%, 置信度: {confidence:.3f}, 盘口评分: {order_book_score:.3f}"
            }
            
            logger.info(f"🎯 市场分析结果: {analysis_result['reason']}")
            logger.info(f"📊 开仓条件: {can_open} (阈值: 置信度{confidence_threshold}, 波动率{volatility_threshold*100}%)")
            
            return analysis_result
            
        except Exception as e:
            logger.error(f"市场分析错误: {e}")
            return {'can_open_position': False, 'reason': f'分析错误: {e}'}

    def calculate_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """计算技术指标"""
        try:
            # RSI
            delta = df['close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            df['rsi'] = 100 - (100 / (1 + rs))
            
            # MACD
            exp1 = df['close'].ewm(span=12).mean()
            exp2 = df['close'].ewm(span=26).mean()
            df['macd'] = exp1 - exp2
            df['macd_signal'] = df['macd'].ewm(span=9).mean()
            
            # 布林带
            df['bb_middle'] = df['close'].rolling(20).mean()
            bb_std = df['close'].rolling(20).std()
            df['bb_upper'] = df['bb_middle'] + 2 * bb_std
            df['bb_lower'] = df['bb_middle'] - 2 * bb_std
            
            # 成交量加权平均价
            df['vwap'] = (df['close'] * df['volume']).cumsum() / df['volume'].cumsum()
            
        except Exception as e:
            logger.error(f"技术指标计算错误: {e}")
            
        return df

    def calculate_signal_strength(self, df: pd.DataFrame) -> float:
        """计算综合信号强度"""
        try:
            signals = []
            
            # RSI 信号
            rsi = df['rsi'].iloc[-1]
            if not pd.isna(rsi):
                rsi_signal = 1 - abs(rsi - 50) / 50  # 越接近50信号越强
                signals.append(rsi_signal * 0.3)
            
            # MACD 信号
            macd = df['macd'].iloc[-1]
            macd_signal = df['macd_signal'].iloc[-1]
            if not pd.isna(macd) and not pd.isna(macd_signal):
                macd_strength = abs(macd - macd_signal) / (abs(macd) + abs(macd_signal) + 1e-8)
                signals.append(macd_strength * 0.4)
            
            # 布林带信号
            close = df['close'].iloc[-1]
            bb_upper = df['bb_upper'].iloc[-1]
            bb_lower = df['bb_lower'].iloc[-1]
            if not pd.isna(bb_upper) and not pd.isna(bb_lower):
                bb_width = (bb_upper - bb_lower) / df['bb_middle'].iloc[-1]
                bb_position = (close - bb_lower) / (bb_upper - bb_lower)
                bb_signal = 1 - 2 * abs(bb_position - 0.5)  # 越接近中间信号越强
                signals.append(bb_signal * 0.3)
            
            # 综合信号强度
            if signals:
                strength = sum(signals) / len(signals)
                return max(0, min(1, strength))
            else:
                return 0.5
                
        except Exception as e:
            logger.error(f"信号强度计算错误: {e}")
            return 0.5

    def should_open_position(self, symbol: str, df: pd.DataFrame, order_book_data: Dict = None) -> Dict:
        """判断是否应该开仓"""
        analysis = self.analyze_market_condition(df, order_book_data)
        
        decision = {
            'should_open': analysis['can_open_position'],
            'confidence': analysis['confidence'],
            'order_book_score': analysis.get('order_book_score', 0),
            'reason': analysis['reason'],
            'signal_strength': analysis['signal_strength'],
            'volatility': analysis['volatility']
        }
        
        if decision['should_open']:
            logger.info(f"✅ {symbol} 开仓建议: YES - {decision['reason']}")
        else:
            logger.info(f"❌ {symbol} 开仓建议: NO - {decision['reason']}")
            
        return decision

    def calculate_position_size(self, symbol: str, current_price: float) -> float:
        """计算仓位大小"""
        try:
            position_value = self.current_balance * self.first_position_ratio
            position_size = position_value * self.leverage / current_price
            
            logger.info(f"💰 {symbol} 仓位计算: 价值${position_value:.2f}, 数量{position_size:.6f}")
            return position_size
            
        except Exception as e:
            logger.error(f"仓位计算错误: {e}")
            return 0.0

    def execute_trade(self, symbol: str, action: str, quantity: float, price: float, reason: str):
        """执行交易"""
        try:
            trade = {
                'symbol': symbol,
                'action': action,
                'quantity': quantity,
                'price': price,
                'timestamp': datetime.now(),
                'reason': reason,
                'balance_before': self.current_balance
            }
            
            # 模拟交易执行
            if action == 'BUY':
                cost = quantity * price
                self.current_balance -= cost / self.leverage  # 考虑到杠杆
                logger.info(f"🟢 买入 {symbol}: {quantity:.6f} @ ${price:.2f}, 成本: ${cost/self.leverage:.2f}")
            elif action == 'SELL':
                revenue = quantity * price
                self.current_balance += revenue / self.leverage
                logger.info(f"🔴 卖出 {symbol}: {quantity:.6f} @ ${price:.2f}, 收益: ${revenue/self.leverage:.2f}")
            
            trade['balance_after'] = self.current_balance
            self.trade_history.append(trade)
            
            return True
            
        except Exception as e:
            logger.error(f"交易执行错误: {e}")
            return False

# 测试函数
def test_enhanced_strategy():
    """测试增强策略"""
    logger.info("🧪 开始测试终极增强策略...")
    
    # 创建策略实例
    strategy = UltimateEnhancedStrategy()
    
    # 创建测试数据
    dates = pd.date_range(start='2024-01-01', periods=100, freq='H')
    test_data = pd.DataFrame({
        'open': np.random.normal(50000, 1000, 100),
        'high': np.random.normal(50500, 1000, 100),
        'low': np.random.normal(49500, 1000, 100),
        'close': np.random.normal(50000, 1000, 100),
        'volume': np.random.normal(1000, 100, 100)
    }, index=dates)
    
    # 模拟盘口数据
    order_book_data = {
        'bids': [[49900, 1.5], [49850, 2.0], [49800, 1.8]],
        'asks': [[50100, 1.2], [50150, 1.5], [50200, 2.0]]
    }
    
    # 测试开仓决策
    decision = strategy.should_open_position('BTCUSDT', test_data, order_book_data)
    
    logger.info(f"🎯 测试结果: {decision}")
    
    if decision['should_open']:
        # 测试仓位计算
        position_size = strategy.calculate_position_size('BTCUSDT', 50000)
        logger.info(f"💰 测试仓位大小: {position_size}")
        
        # 测试交易执行
        strategy.execute_trade('BTCUSDT', 'BUY', position_size, 50000, '测试交易')
    
    logger.info("✅ 终极增强策略测试完成")
    return decision

if __name__ == "__main__":
    # 运行测试
    test_result = test_enhanced_strategy()
    print(f"\n🎊 最终测试结果: {test_result}")
