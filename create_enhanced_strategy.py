import os

# 完整的文件内容
full_content = '''# enhanced_strategy_with_orderbook.py
# 完整的智能盘口评分系统 - 直接可运行版本

import time
from typing import Dict, Any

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
            
            # 动量分数暂时设为中性（需要交易数据）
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


def add_orderbook_filter_to_strategy(strategy):
    """
    将盘口过滤器快速集成到现有策略中
    使用方式: 在策略初始化后调用此函数
    """
    
    # 创建过滤器实例
    strategy.orderbook_filter = IntelligentOpeningFilter(strategy.exchange)
    strategy.orderbook_filter.set_original_thresholds(
        getattr(strategy, 'confidence_threshold', 0.40),
        getattr(strategy, 'volatility_threshold', 0.02)
    )
    
    # 保存原始方法
    original_generate_signal = strategy.generate_signal
    
    # 创建新的信号生成方法
    def new_generate_signal(symbol, data):
        # 生成原始信号
        original_signal = original_generate_signal(symbol, data)
        
        # 如果不是持有信号，应用盘口过滤器
        if original_signal.get('action') != 'hold':
            print(f"\\n🔍 检查 {symbol} 的开仓条件...")
            should_open = strategy.orderbook_filter.should_open_position(
                symbol, data, original_signal
            )
            
            if should_open:
                print(f"✅ 最终决定: 开仓 {symbol}")
                return original_signal
            else:
                print(f"❌ 最终决定: 放弃开仓 {symbol}")
                return {'action': 'hold', 'reason': 'orderbook_filter_rejected'}
        
        return original_signal
    
    # 替换方法
    strategy.generate_signal = new_generate_signal
    
    print("=" * 60)
    print("✅ 智能盘口评分系统已成功集成!")
    print("�� 系统特点:")
    print("   • 评分制而非硬性过滤")
    print("   • 动态阈值根据市场状态调整") 
    print("   • 盘口优秀时放宽技术指标条件")
    print("   • 避免过度过滤导致零交易")
    print("=" * 60)
    
    return strategy


# ==================== 使用示例 ====================
if __name__ == "__main__":
    print("🚀 智能盘口评分系统演示")
    print("=" * 50)
    
    # 模拟一个策略类用于演示
    class DemoStrategy:
        def __init__(self, exchange):
            self.exchange = exchange
            self.confidence_threshold = 0.40
            self.volatility_threshold = 0.02
        
        def generate_signal(self, symbol, data):
            # 模拟生成信号
            return {
                'action': 'buy',
                'confidence': 0.45,
                'volatility': 0.025,
                'reason': 'demo_signal'
            }
    
    # 模拟exchange对象
    class MockExchange:
        def fetch_order_book(self, symbol, limit):
            # 模拟盘口数据
            return {
                'bids': [[50000, 1.5], [49999, 2.0], [49998, 1.0]],
                'asks': [[50001, 1.2], [50002, 1.8], [50003, 0.9]]
            }
    
    # 演示集成过程
    print("1. 创建策略实例...")
    exchange = MockExchange()
    strategy = DemoStrategy(exchange)
    
    print("2. 集成盘口过滤器...")
    enhanced_strategy = add_orderbook_filter_to_strategy(strategy)
    
    print("\\n3. 测试信号生成...")
    test_symbol = "BTCUSDT"
    test_data = {
        'current_price': 50000,
        'volatility': 0.03,
        'trend_strength': 0.002
    }
    
    final_signal = enhanced_strategy.generate_signal(test_symbol, test_data)
    print(f"\\n📈 最终信号: {final_signal}")
    
    print("\\n🎉 演示完成! 现在您可以将此系统集成到您的真实策略中。")
'''

# 写入文件
with open('enhanced_strategy_with_orderbook.py', 'w', encoding='utf-8') as f:
    f.write(full_content)

print("✅ 文件 enhanced_strategy_with_orderbook.py 创建成功！")
print("🚀 现在可以运行: python enhanced_strategy_with_orderbook.py")
