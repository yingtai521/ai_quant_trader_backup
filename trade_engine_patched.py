import time
import logging
from datetime import datetime
# 配置通过config实例访问, ADD_POSITION_CONFIG, DYNAMIC_TAKE_PROFIT, EXCHANGE_CONFIG

class Position:
    def __init__(self, symbol, avg_cost, margin, side, leverage=100):
        self.symbol = symbol
        self.avg_cost = avg_cost
        self.margin = margin
        self.side = side  # 'long' 或 'short'
        self.leverage = leverage
        self.add_count = 0
        self.last_add_time = None
        self.current_profit = 0.0
        
        # 移动止盈相关
        self.highest_profit = 0.0
        self.highest_price = avg_cost if side == 'long' else avg_cost
        self.lowest_price = avg_cost if side == 'short' else avg_cost
        self.take_profit_level = None
        self.peak_profit = 0.0

class TradeEngine:
    def __init__(self, data_loader, exchange_api):
        self.data_loader = data_loader
        self.exchange_api = exchange_api
        self.positions = {}
        self.daily_pnl = 0.0
        
        # 从配置加载参数
        self.initial_position_percent = RISK_CONFIG['initial_position_percent']
        self.stop_loss_percent = RISK_CONFIG['stop_loss_percent']
        self.daily_stop_loss_percent = RISK_CONFIG['daily_stop_loss_percent']
        
        self.add_interval_percent = ADD_POSITION_CONFIG['add_interval_percent']
        self.add_profit_ratio = ADD_POSITION_CONFIG['add_profit_ratio']
        self.max_add_count = ADD_POSITION_CONFIG['max_add_count']
        self.stop_add_percent = ADD_POSITION_CONFIG['stop_add_percent']
        
        # 动态止盈参数
        self.level1_trigger = DYNAMIC_TAKE_PROFIT['level1_trigger']
        self.level1_drawdown = DYNAMIC_TAKE_PROFIT['level1_drawdown']
        self.level2_trigger = DYNAMIC_TAKE_PROFIT['level2_trigger']
        self.level2_drawdown = DYNAMIC_TAKE_PROFIT['level2_drawdown']
        
        self.leverage = EXCHANGE_CONFIG['leverage']
        
        self.setup_logging()
    
    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('trading.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def calculate_position_size(self, total_balance, percent):
        """计算仓位大小（考虑杠杆）"""
        position_value = total_balance * percent / 100
        margin_required = position_value / self.leverage
        return margin_required, position_value
    
    def calculate_current_profit(self, current_price, position):
        """计算当前盈利金额（支持多空）"""
        position_value = position.margin * self.leverage
        
        if position.side == 'long':
            profit = position_value * (current_price - position.avg_cost) / position.avg_cost
        else:  # short
            profit = position_value * (position.avg_cost - current_price) / position.avg_cost
        
        position.current_profit = profit
        return profit
    
    def update_highest_profit(self, current_price, position):
        """更新最高盈利记录（支持多空）"""
        current_profit = self.calculate_current_profit(current_price, position)
        
        # 更新最高盈利和价格
        if current_profit > position.highest_profit:
            position.highest_profit = current_profit
            if position.side == 'long':
                position.highest_price = current_price
            else:  # short
                position.lowest_price = current_price
        
        # 确定止盈级别（基于盈利百分比）
        position_value = position.margin * self.leverage
        profit_percent = abs(current_profit / position_value) * 100
        
        if profit_percent >= self.level2_trigger:
            position.take_profit_level = 'level2'
            if current_profit > position.peak_profit:
                position.peak_profit = current_profit
        elif profit_percent >= self.level1_trigger:
            position.take_profit_level = 'level1'
            if current_profit > position.peak_profit:
                position.peak_profit = current_profit
    
    def check_take_profit(self, current_price, position):
        """移动止盈检查（支持多空）"""
        if position.margin == 0:
            return False
        
        # 更新最高盈利记录
        self.update_highest_profit(current_price, position)
        
        current_profit = self.calculate_current_profit(current_price, position)
        
        # 如果没有达到任何止盈级别，返回False
        if position.take_profit_level is None:
            return False
        
        # 计算从最高点的回撤
        drawdown_from_peak = position.highest_profit - current_profit
        
        # 根据当前级别确定回撤阈值
        if position.take_profit_level == 'level2':
            drawdown_threshold = position.peak_profit * (self.level2_drawdown / 100)
        else:  # level1
            drawdown_threshold = position.peak_profit * (self.level1_drawdown / 100)
        
        # 检查是否触发止盈
        if drawdown_from_peak >= drawdown_threshold:
            level = position.take_profit_level
            self.logger.info(f"🎯 {position.side} {level}移动止盈触发！最高盈利: ${position.highest_profit:.2f}, "
                           f"当前盈利: ${current_profit:.2f}, 回撤: ${drawdown_from_peak:.2f}")
            return True
        
        return False
    
    def check_stop_loss(self, current_price, position):
        """检查止损条件（支持多空）"""
        if position.margin == 0:
            return False
        
        current_profit = self.calculate_current_profit(current_price, position)
        
        # 止损基于总资金百分比
        total_balance = self.exchange_api.get_balance()
        if total_balance is None:
            return False
        
        current_loss = -current_profit  # 亏损为负值
        loss_percent = (current_loss / total_balance) * 100
        
        if loss_percent >= self.stop_loss_percent:
            self.logger.info(f"🛑 {position.side}止损触发！当前亏损: ${current_loss:.2f}, 占总资金: {loss_percent:.2f}%")
            return True
        
        return False
    
    def open_position(self, symbol, side, current_price):
        """开仓（支持多空）"""
        try:
            balance = self.exchange_api.get_balance()
            if balance is None:
                return False
            
            margin, position_value = self.calculate_position_size(balance, self.initial_position_percent)
            
            # 执行开仓
            order_id = self.exchange_api.place_order(symbol, side, 'market', position_value)
            if order_id:
                position = Position(symbol, current_price, margin, side, self.leverage)
                self.positions[symbol] = position
                self.logger.info(f"🎯 {side}开仓成功！仓位价值: ${position_value:.2f}, "
                               f"保证金: ${margin:.2f}, 价格: {current_price}")
                return True
            return False
        except Exception as e:
            self.logger.error(f"{side}开仓失败: {e}")
            return False
    
    def should_add_position(self, current_price, position):
        """检查是否应该加仓（支持多空）"""
        if position.add_count >= self.max_add_count:
            return False
        
        # 计算总涨幅/跌幅
        if position.side == 'long':
            total_change = (current_price - position.avg_cost) / position.avg_cost * 100
            if total_change >= self.stop_add_percent:
                return False
        else:  # short
            total_change = (position.avg_cost - current_price) / position.avg_cost * 100
            if total_change >= self.stop_add_percent:
                return False
        
        # 计算自上次加仓后的价格变化
        if position.last_add_time is None:
            # 第一次加仓检查
            base_price = position.avg_cost
        else:
            # 后续加仓基于上次加仓后的价格
            if position.side == 'long':
                base_price = position.avg_cost * (1 + position.add_count * self.add_interval_percent / 100)
            else:  # short
                base_price = position.avg_cost * (1 - position.add_count * self.add_interval_percent / 100)
        
        if position.side == 'long':
            price_change = (current_price - base_price) / base_price * 100
        else:  # short
            price_change = (base_price - current_price) / base_price * 100
        
        if price_change >= self.add_interval_percent:
            return True
        
        return False
    
    def add_to_position(self, symbol, current_price):
        """加仓"""
        try:
            position = self.positions.get(symbol)
            if not position:
                return False
            
            # 计算当前盈利
            current_profit = self.calculate_current_profit(current_price, position)
            
            # 计算加仓金额（新增盈利的80%）
            if position.add_count == 0:
                # 第一次加仓：基于首仓盈利计算
                add_margin = current_profit * self.add_profit_ratio
            else:
                # 后续加仓：基于上次加仓后的新增盈利
                previous_position_value = (position.margin - current_profit / self.leverage) * self.leverage
                current_position_value = position.margin * self.leverage
                new_profit = current_position_value - previous_position_value
                add_margin = new_profit * self.add_profit_ratio
            
            if add_margin <= 0:
                return False
            
            # 计算加仓的仓位价值
            add_position_value = add_margin * self.leverage
            
            # 执行加仓
            order_id = self.exchange_api.place_order(symbol, position.side, 'market', add_position_value)
            if order_id:
                # 更新平均成本和保证金
                total_position_value = (position.margin * self.leverage) + add_position_value
                total_margin = position.margin + add_margin
                new_avg_cost = (position.avg_cost * position.margin + current_price * add_margin) / total_margin
                
                position.avg_cost = new_avg_cost
                position.margin = total_margin
                position.add_count += 1
                position.last_add_time = datetime.now()
                
                # 重置横盘监控计时器
                if hasattr(self, 'ai_strategy'):
                    self.ai_strategy.reset_sideways_monitor(position)
                
                self.logger.info(f"📈 加仓成功！次数: {position.add_count}, 加仓价值: ${add_position_value:.2f}, "
                               f"新均价: {position.avg_cost:.2f}, 总保证金: ${position.margin:.2f}")
                return True
            return False
        except Exception as e:
            self.logger.error(f"加仓失败: {e}")
            return False
    
    def close_position(self, symbol, reason="手动平仓"):
        """平仓"""
        try:
            position = self.positions.get(symbol)
            if not position:
                return False
            
            # 计算平仓时的盈利
            current_price = self.data_loader.get_current_price()
            if current_price:
                profit = self.calculate_current_profit(current_price, position)
                self.daily_pnl += profit
            
            # 执行平仓
            position_value = position.margin * self.leverage
            order_id = self.exchange_api.place_order(symbol, 'sell' if position.side == 'buy' else 'buy', 
                                                   'market', position_value)
            if order_id:
                self.logger.info(f"🏁 平仓成功！原因: {reason}, 最终盈利: ${profit:.2f} USDT")
                del self.positions[symbol]
                return True
            return False
        except Exception as e:
            self.logger.error(f"平仓失败: {e}")
            return False