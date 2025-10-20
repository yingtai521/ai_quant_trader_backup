import re

# 读取原始策略文件
with open('fixed_multi_coin_strategy.py', 'r') as f:
    content = f.read()

# 在文件开头添加导入
if 'from typing import' not in content:
    # 在第一个import语句后添加typing导入
    content = content.replace(
        'import',
        'import time\nfrom typing import Dict, Any\nimport'
    )

# 在类定义前添加盘口评分系统
class_def_pattern = r'class\s+\w+.*?:'

# 盘口评分系统代码
orderbook_system = '''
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

'''

# 在类定义前插入盘口评分系统
match = re.search(class_def_pattern, content)
if match:
    class_start = match.start()
    # 在类定义前插入
    content = content[:class_start] + orderbook_system + content[class_start:]

# 在策略类的 __init__ 方法中添加盘口过滤器初始化
init_method_pattern = r'def __init__\(self.*?\):'
init_match = re.search(init_method_pattern, content, re.DOTALL)
if init_match:
    # 找到 __init__ 方法体开始的位置
    init_start = init_match.end()
    # 找到方法体的开始（第一个缩进的行）
    brace_match = re.search(r':\s*\n\s+', content[init_start:])
    if brace_match:
        method_body_start = init_start + brace_match.end()
        
        # 添加盘口过滤器初始化代码
        filter_init_code = '''
        # 初始化智能盘口过滤器
        self.orderbook_filter = IntelligentOpeningFilter(self.exchange)
        '''
        
        content = content[:method_body_start] + filter_init_code + content[method_body_start:]

# 在 generate_signal 方法中添加盘口过滤逻辑
signal_method_pattern = r'def generate_signal\(self,\s*symbol,\s*data\):'
signal_match = re.search(signal_method_pattern, content)
if signal_match:
    signal_start = signal_match.start()
    
    # 找到 generate_signal 方法的结束（通过缩进判断）
    # 简单方法：在方法开始后找到第一个 return 语句
    return_pattern = r'return\s+\{.*?action.*?\}'
    return_match = re.search(return_pattern, content[signal_start:], re.DOTALL)
    
    if return_match:
        return_start = signal_start + return_match.start()
        return_end = signal_start + return_match.end()
        
        # 提取原始的 return 语句
        original_return = content[return_start:return_end]
        
        # 创建新的返回逻辑
        new_return_logic = f'''
        # 应用盘口过滤器
        if original_signal.get('action') != 'hold':
            print(f"\\\\n🔍 检查 {{symbol}} 的开仓条件...")
            should_open = self.orderbook_filter.should_open_position(
                symbol, data, original_signal
            )
            
            if should_open:
                print(f"✅ 最终决定: 开仓 {{symbol}}")
                return original_signal
            else:
                print(f"❌ 最终决定: 放弃开仓 {{symbol}}")
                return {{'action': 'hold', 'reason': 'orderbook_filter_rejected'}}
        
        {original_return}
        '''
        
        # 替换原始的 return 逻辑
        content = content[:return_start] + new_return_logic + content[return_end:]
        
        # 还需要修改方法开始部分来保存原始信号
        method_body_pattern = r'def generate_signal\(self,\s*symbol,\s*data\):(.*?)return'
        method_body_match = re.search(method_body_pattern, content[signal_start:], re.DOTALL)
        if method_body_match:
            method_body = method_body_match.group(1)
            # 在方法体开始添加原始信号保存
            new_method_body = method_body.replace(
                '# 原有的信号生成逻辑',
                '# 原有的信号生成逻辑\\n        original_signal = '
            )
            content = content.replace(method_body, new_method_body)

# 保存修改后的文件
with open('fixed_multi_coin_strategy_enhanced.py', 'w') as f:
    f.write(content)

print("✅ 策略文件增强完成!")
print("📁 新文件: fixed_multi_coin_strategy_enhanced.py")
print("🚀 现在可以测试增强后的策略了!")
