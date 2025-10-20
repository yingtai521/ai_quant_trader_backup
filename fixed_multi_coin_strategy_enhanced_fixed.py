import time
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class FixedMultiCoinStrategyEnhanced:
    class MockPosition:
        def __init__(self, entry_price, quantity):
            self.entry_price = entry_price
            self.quantity = quantity
            self.stoploss_price = entry_price * 0.99
            self.open_time = int(time.time())
    
    def __init__(self):
        self.total_balance = 10000
        self.positions = {}
        self.order_book_threshold = 0.5
        self.consolidation_timers = {}
        
    def calculate_order_book_score(self, order_book):
        """计算盘口评分"""
        try:
            bid_volume = sum([bid[1] for bid in order_book.get('bids', [])[:5]])
            ask_volume = sum([ask[1] for ask in order_book.get('asks', [])[:5]])
            if bid_volume + ask_volume == 0:
                return 0
            return bid_volume / (bid_volume + ask_volume)
        except Exception as e:
            logger.error(f"盘口评分计算错误: {e}")
            return 0
    
    def calculate_position_size(self, symbol, price):
        """计算仓位大小 - 总资金的50%"""
        return self.total_balance * 0.5
    
    def should_open_position(self, symbol, current_price, order_book):
        """判断是否应该开仓"""
        try:
            # 检查盘口评分
            order_book_score = self.calculate_order_book_score(order_book)
            
            # 如果已经有仓位，不再开新仓
            if symbol in self.positions and len(self.positions[symbol]) > 0:
                return False
                
            # 盘口评分高于阈值才开仓
            return order_book_score > self.order_book_threshold
            
        except Exception as e:
            logger.error(f"开仓判断错误 {symbol}: {e}")
            return False
    
    def open_position(self, symbol, current_price, order_book):
        """开仓"""
        try:
            if symbol not in self.positions:
                self.positions[symbol] = []
            
            position_size = self.calculate_position_size(symbol, current_price)
            quantity = position_size / current_price
            
            position = self.MockPosition(current_price, quantity)
            self.positions[symbol].append(position)
            
            logger.info(f"🎯 {symbol} 开仓成功: 价格{current_price:.4f}, 数量{quantity:.4f}")
            
        except Exception as e:
            logger.error(f"开仓错误 {symbol}: {e}")
    
    def should_add_to_position(self, symbol, current_price):
        """判断是否应该加仓"""
        try:
            if symbol not in self.positions or len(self.positions[symbol]) == 0:
                return False
            
            # 检查是否达到最大加仓次数
            if len(self.positions[symbol]) >= 6:  # 1次首仓 + 5次加仓
                return False
            
            # 获取初始开仓价
            initial_price = self.positions[symbol][0].entry_price
            
            # 计算加仓间隔
            add_intervals = [0.005, 0.01, 0.015, 0.02, 0.025]  # 0.5%, 1%, 1.5%, 2%, 2.5%
            current_add_count = len(self.positions[symbol]) - 1  # 已经加仓的次数
            
            if current_add_count < len(add_intervals):
                target_price = initial_price * (1 + add_intervals[current_add_count])
                return current_price >= target_price
            
            return False
            
        except Exception as e:
            logger.error(f"加仓判断错误 {symbol}: {e}")
            return False
    
    def add_to_position(self, symbol, current_price):
        """加仓"""
        try:
            if symbol not in self.positions:
                return
                
            # 计算加仓金额 (首仓的40%)
            first_position = self.positions[symbol][0]
            first_position_size = first_position.entry_price * first_position.quantity
            add_size = first_position_size * 0.4
            add_quantity = add_size / current_price
            
            # 创建新仓位
            new_position = self.MockPosition(current_price, add_quantity)
            self.positions[symbol].append(new_position)
            
            # 重置横盘计时器
            self.update_consolidation_timer(symbol)
            
            logger.info(f"🔼 {symbol} 第{len(self.positions[symbol])}次加仓: 价格{current_price:.4f}")
            
        except Exception as e:
            logger.error(f"加仓错误 {symbol}: {e}")
    
    def check_consolidation_exit(self, symbol, current_price, current_time):
        """检查横盘退出条件"""
        try:
            if symbol not in self.positions or len(self.positions[symbol]) < 3:  # 加仓2次后
                return False
            
            # 检查是否浮盈
            total_value = 0
            total_cost = 0
            for position in self.positions[symbol]:
                total_value += current_price * position.quantity
                total_cost += position.entry_price * position.quantity
            
            if total_value <= total_cost:  # 浮亏状态不触发
                return False
            
            # 检查横盘时间
            if symbol not in self.consolidation_timers:
                self.consolidation_timers[symbol] = current_time
                return False
            
            time_diff = current_time - self.consolidation_timers[symbol]
            if time_diff >= 3600:  # 1小时
                logger.info(f"横盘退出触发: {symbol}, 加仓次数: {len(self.positions[symbol])}, 持仓时间: {time_diff}秒")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"横盘退出检查错误 {symbol}: {e}")
            return False
    
    def update_consolidation_timer(self, symbol):
        """更新横盘计时器（加仓时重置）"""
        self.consolidation_timers[symbol] = int(time.time())
        logger.info(f"横盘计时器重置: {symbol}, 时间: {self.consolidation_timers[symbol]}")
    
    def check_exit_conditions(self, symbol, current_price, current_time):
        """检查所有退出条件"""
        try:
            # 检查横盘退出
            if self.check_consolidation_exit(symbol, current_price, current_time):
                return "consolidation_exit"
            
            # 这里可以添加其他退出条件的检查
            # 比如止损、追踪止盈等
            
            return None
            
        except Exception as e:
            logger.error(f"退出条件检查错误 {symbol}: {e}")
            return None

if __name__ == "__main__":
    # 测试策略类
    strategy = FixedMultiCoinStrategyEnhanced()
    
    # 测试基本功能
    order_book = {
        'bids': [[100, 10], [99.9, 15]],
        'asks': [[100.1, 10], [100.2, 15]]
    }
    
    print("✅ 策略类测试:")
    print(f"盘口评分: {strategy.calculate_order_book_score(order_book)}")
    print(f"仓位计算: {strategy.calculate_position_size('BTCUSDT', 100)}")
    print(f"应该开仓: {strategy.should_open_position('BTCUSDT', 100, order_book)}")
    
    # 测试开仓
    if strategy.should_open_position('BTCUSDT', 100, order_book):
        strategy.open_position('BTCUSDT', 100, order_book)
        print(f"开仓后仓位: {len(strategy.positions.get('BTCUSDT', []))}")
    
    print("🎉 策略类修复完成！")
