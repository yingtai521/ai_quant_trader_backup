import numpy as np
import pandas as pd
from typing import Dict, List, Tuple

class ExperienceBasedStrategy:
    """
    基于您手动交易经验的量化策略
    核心理念: 牺牲胜率换取高盈亏比
    """
    
    def __init__(self):
        # 您的核心交易参数
        self.initial_balance = 10000
        self.first_position_ratio = 0.005  # 0.5% - 您的风险偏好
        self.leverage = 100
        
        # 基于您经验的优化参数
        self.trend_threshold = 0.003  # 只交易明显趋势 (>0.3%)
        self.stop_loss = 0.015  # 1.5%止损 - 给趋势更多空间
        self.take_profit = 0.03  # 3%止盈 - 追求更高盈亏比
        self.pyramid_interval = 0.003  # 0.3%加仓间隔
        
        # 风险管理 - 您强调的重点
        self.daily_loss_limit = 0.05  # 单日亏损5%
        self.max_consecutive_losses = 3  # 最大连续亏损次数
        
        # 状态变量
        self.daily_losses = 0
        self.consecutive_losses = 0
        self.trades_today = 0
        
    def should_open_position(self, prices: List[float], current_index: int) -> Tuple[bool, int]:
        """
        基于您经验的开仓决策
        返回: (是否开仓, 方向)
        """
        if len(prices) < 50:
            return False, 0
            
        # 计算趋势强度 - 您的趋势判断逻辑
        short_ma = np.mean(prices[current_index-10:current_index])
        long_ma = np.mean(prices[current_index-30:current_index])
        trend_strength = (short_ma - long_ma) / long_ma
        
        # 您的开仓条件: 只在明显趋势时开仓
        if abs(trend_strength) < self.trend_threshold:
            return False, 0  # 震荡市，不开仓
            
        # 检查波动率 - 您的市场状态判断
        recent_volatility = np.std(prices[current_index-20:current_index]) / np.mean(prices[current_index-20:current_index])
        if recent_volatility < 0.001:
            return False, 0  # 市场太平静，不开仓
            
        # 风险管理检查
        if self.daily_losses >= self.daily_loss_limit * self.initial_balance:
            return False, 0  # 达到单日亏损限制
            
        if self.consecutive_losses >= self.max_consecutive_losses:
            return False, 0  # 连续亏损过多，暂停交易
            
        # 确定方向
        direction = 1 if trend_strength > 0 else -1
        return True, direction
    
    def calculate_position_size(self, current_price: float) -> Tuple[float, float]:
        """计算仓位规模"""
        margin = self.initial_balance * self.first_position_ratio
        quantity = (margin * self.leverage) / current_price
        return margin, quantity
    
    def should_add_position(self, entry_price: float, current_price: float, 
                          direction: int, current_profit: float, pyramid_count: int) -> bool:
        """
        基于您经验的加仓决策
        """
        if pyramid_count >= 10:  # 最大加仓次数
            return False
            
        if current_profit <= 0:  # 只在盈利时加仓
            return False
            
        # 您的加仓逻辑: 趋势持续就加仓
        price_move = abs(current_price - entry_price) / entry_price
        required_move = self.pyramid_interval * (pyramid_count + 1)
        
        return price_move >= required_move
    
    def should_close_position(self, entry_price: float, current_price: float,
                            direction: int, current_profit: float, holding_bars: int) -> Tuple[bool, str]:
        """
        基于您经验的平仓决策
        返回: (是否平仓, 平仓原因)
        """
        price_change = (current_price - entry_price) / entry_price * direction
        
        # 止损逻辑
        if price_change <= -self.stop_loss:
            self.daily_losses += abs(current_profit)
            self.consecutive_losses += 1
            return True, "stop_loss"
            
        # 止盈逻辑  
        if price_change >= self.take_profit:
            self.consecutive_losses = 0
            return True, "take_profit"
            
        # 时间止损 - 您的经验: 持仓过久无进展则平仓
        if holding_bars > 50 and abs(price_change) < 0.005:  # 50根K线无进展
            if current_profit < 0:
                self.daily_losses += abs(current_profit)
                self.consecutive_losses += 1
            else:
                self.consecutive_losses = 0
            return True, "time_stop"
            
        return False, "hold"
    
    def run_strategy(self, prices: List[float]) -> Dict:
        """
        运行基于您经验的策略
        """
        print("🚀 运行基于您交易经验的策略")
        print("=" * 50)
        
        # 重置状态
        balance = self.initial_balance
        position = None
        trades = []
        
        for i in range(50, len(prices)):
            current_price = prices[i]
            
            # 无仓位时的逻辑
            if position is None:
                should_open, direction = self.should_open_position(prices, i)
                if should_open:
                    margin, quantity = self.calculate_position_size(current_price)
                    position = {
                        'entry_price': current_price,
                        'direction': direction,
                        'quantity': quantity,
                        'margin': margin,
                        'pyramid_count': 0,
                        'entry_index': i,
                        'total_quantity': quantity,
                        'total_margin': margin
                    }
                    trades.append({
                        'action': 'OPEN',
                        'price': current_price,
                        'direction': direction,
                        'margin': margin
                    })
                    print(f"开仓: 价格${current_price:.2f}, 方向{'多' if direction == 1 else '空'}")
            
            # 有仓位时的逻辑
            else:
                # 计算当前盈亏
                current_value = position['total_quantity'] * current_price
                total_invested = position['total_margin'] * self.leverage
                current_profit = current_value - total_invested - position['total_margin']
                
                # 检查平仓条件
                holding_bars = i - position['entry_index']
                should_close, close_reason = self.should_close_position(
                    position['entry_price'], current_price, 
                    position['direction'], current_profit, holding_bars
                )
                
                if should_close:
                    balance += current_profit
                    trades.append({
                        'action': close_reason.upper(),
                        'price': current_price,
                        'profit': current_profit,
                        'pyramid_count': position['pyramid_count']
                    })
                    print(f"平仓[{close_reason}]: 价格${current_price:.2f}, 盈亏${current_profit:.2f}")
                    position = None
                    continue
                
                # 检查加仓条件
                if self.should_add_position(
                    position['entry_price'], current_price,
                    position['direction'], current_profit, position['pyramid_count']
                ):
                    add_margin = current_profit * 0.8  # 盈利的80%加仓
                    add_quantity = (add_margin * self.leverage) / current_price
                    
                    position['total_margin'] += add_margin
                    position['total_quantity'] += add_quantity
                    position['pyramid_count'] += 1
                    
                    trades.append({
                        'action': 'PYRAMID',
                        'price': current_price,
                        'add_margin': add_margin,
                        'count': position['pyramid_count']
                    })
                    print(f"第{position['pyramid_count']}次加仓: 价格${current_price:.2f}")
        
        # 计算最终结果
        final_balance = balance
        returns = (final_balance - self.initial_balance) / self.initial_balance * 100
        
        # 分析交易质量
        closing_trades = [t for t in trades if t['action'] in ['STOP_LOSS', 'TAKE_PROFIT', 'TIME_STOP']]
        if closing_trades:
            profit_trades = [t for t in closing_trades if t['profit'] > 0]
            loss_trades = [t for t in closing_trades if t['profit'] < 0]
            
            win_rate = len(profit_trades) / len(closing_trades)
            avg_win = np.mean([t['profit'] for t in profit_trades]) if profit_trades else 0
            avg_loss = np.mean([t['profit'] for t in loss_trades]) if loss_trades else 0
            profit_factor = abs(avg_win / avg_loss) if avg_loss != 0 else float('inf')
        else:
            win_rate = avg_win = avg_loss = profit_factor = 0
        
        result = {
            'initial_balance': self.initial_balance,
            'final_balance': final_balance,
            'returns': returns,
            'total_trades': len(closing_trades),
            'win_rate': win_rate,
            'profit_factor': profit_factor,
            'avg_win': avg_win,
            'avg_loss': avg_loss
        }
        
        return result

# 测试策略
print("🎯 测试基于您经验的策略")
print("=" * 50)

# 创建测试数据 - 模拟真实市场
np.random.seed(42)
# 上涨趋势
bull_market = [50000 * (1 + 0.0008 * i + 0.01 * np.random.normal()) for i in range(500)]
# 下跌趋势  
bear_market = [50000 * (1 - 0.0006 * i + 0.01 * np.random.normal()) for i in range(500)]
# 震荡市
sideway_market = [50000 + 1000 * np.sin(i/20) + 500 * np.random.normal() for i in range(500)]

strategies = {
    '上涨趋势': bull_market,
    '下跌趋势': bear_market, 
    '震荡市场': sideway_market
}

strategy = ExperienceBasedStrategy()

for name, prices in strategies.items():
    price_change = (prices[-1] - prices[0]) / prices[0] * 100
    print(f"\n📈 {name}: 价格变化 {price_change:.2f}%")
    
    result = strategy.run_strategy(prices)
    
    print(f"策略表现:")
    print(f"  收益率: {result['returns']:.2f}%")
    print(f"  交易次数: {result['total_trades']}")
    print(f"  胜率: {result['win_rate']:.1%}")
    print(f"  盈亏比: {result['profit_factor']:.2f}")
    print(f"  平均盈利: ${result['avg_win']:.2f}")
    print(f"  平均亏损: ${result['avg_loss']:.2f}")

print(f"\n💡 策略特点:")
print("  ✅ 只在明显趋势时开仓 (您的经验)")
print("  ✅ 宽松的止损给趋势更多空间") 
print("  ✅ 严格的单日亏损限制")
print("  ✅ 连续亏损后暂停交易")
print("  ✅ 时间止损避免无限期持仓")
