#!/usr/bin/env python3
"""
🎯 杠杆感知动态资金回测系统
考虑不同币种的可用杠杆限制，保持固定仓位价值
"""

import pandas as pd
import numpy as np
import logging
from datetime import datetime
import json

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class LeverageAwareStrategy:
    def __init__(self):
        # 🚨 核心参数
        self.initial_balance = 10000
        self.current_balance = self.initial_balance
        self.target_position_value_ratio = 0.5  # 仓位价值 = 总资金的50%
        self.max_loss_ratio = 0.01              # 1%当前资金止损
        
        # 加仓机制
        self.add_position_ratio = 0.4           # 首仓仓位价值的40%
        self.pyramid_levels = [0.005, 0.01, 0.015, 0.02, 0.025]
        self.max_pyramid = 5
        
        # 止盈机制
        self.trailing_stop_levels = {0.03: 0.25, 0.07: 0.30}
        self.consolidation_start_after = 2
        self.consolidation_exit_hours = 1
        
        # 币种杠杆配置（模拟不同交易所的限制）
        self.symbol_leverage = {
            'BTC/USDT': 100,
            'ETH/USDT': 100, 
            'ADA/USDT': 50,
            'DOT/USDT': 50,
            'AVAX/USDT': 50,
            'LINK/USDT': 50,
            'XRP/USDT': 20,
            'DOGE/USDT': 20
        }
        
        # 交易记录
        self.positions = {}
        self.trade_history = []
        self.balance_history = [self.current_balance]

    def calculate_position_sizes(self, symbol):
        """计算动态仓位大小 - 考虑杠杆限制"""
        # 目标仓位价值（固定为总资金的50%）
        target_position_value = self.current_balance * self.target_position_value_ratio
        
        # 获取该币种的可用杠杆
        available_leverage = self.symbol_leverage.get(symbol, 50)  # 默认50x
        
        # 计算所需保证金
        required_margin = target_position_value / available_leverage
        
        # 计算止损金额（基于当前总资金）
        stop_loss_amount = self.current_balance * self.max_loss_ratio
        
        # 计算加仓仓位价值（首仓仓位价值的40%）
        add_position_value = target_position_value * self.add_position_ratio
        add_position_margin = add_position_value / available_leverage
        
        return {
            'target_position_value': target_position_value,
            'available_leverage': available_leverage,
            'required_margin': required_margin,
            'stop_loss_amount': stop_loss_amount,
            'add_position_value': add_position_value,
            'add_position_margin': add_position_margin
        }

    def execute_trade(self, symbol, action, quantity, price, position_data, reason):
        """执行交易并更新资金"""
        try:
            trade_value = quantity * price
            
            if action == 'BUY':
                # 使用实际保证金（考虑杠杆）
                capital_used = position_data['required_margin']
                self.current_balance -= capital_used
                logger.info(f"🟢 买入 {symbol}: {quantity:.6f} @ ${price:.2f}")
                logger.info(f"   💰 仓位价值: ${position_data['target_position_value']:.2f}")
                logger.info(f"   🎯 使用杠杆: {position_data['available_leverage']}x")
                logger.info(f"   📊 实际保证金: ${capital_used:.2f}")
                logger.info(f"   ��️ 止损金额: ${position_data['stop_loss_amount']:.2f}")
            elif action == 'SELL':
                # 计算盈亏
                entry_value = self.positions.get(symbol, {}).get('entry_value', 0)
                profit_loss = trade_value - entry_value
                capital_returned = position_data['required_margin']
                self.current_balance += capital_returned + profit_loss
                
                logger.info(f"🔴 卖出 {symbol}: {quantity:.6f} @ ${price:.2f}")
                logger.info(f"   📈 盈亏: ${profit_loss:.2f}")
                logger.info(f"   💰 返还保证金: ${capital_returned:.2f}")
            
            # 记录交易
            trade = {
                'symbol': symbol,
                'action': action,
                'quantity': quantity,
                'price': price,
                'timestamp': datetime.now(),
                'reason': reason,
                'balance_after': self.current_balance,
                'position_data': position_data,
                'leverage_used': position_data['available_leverage']
            }
            
            self.trade_history.append(trade)
            self.balance_history.append(self.current_balance)
            
            return True
            
        except Exception as e:
            logger.error(f"交易执行错误: {e}")
            return False

    def run_leverage_aware_backtest(self, symbol_data):
        """运行杠杆感知回测"""
        logger.info(f"🚀 开始杠杆感知动态资金回测")
        
        results = {}
        
        for symbol, data in symbol_data.items():
            logger.info(f"🔍 分析 {symbol}...")
            logger.info(f"   🎯 可用杠杆: {self.symbol_leverage.get(symbol, 50)}x")
            
            # 计算该币种的动态仓位
            position_sizes = self.calculate_position_sizes(symbol)
            
            # 模拟交易逻辑
            trades = self.simulate_trading(symbol, data, position_sizes)
            results[symbol] = {
                'trades': trades,
                'position_sizes': position_sizes,
                'leverage_used': position_sizes['available_leverage']
            }
        
        return results

    def simulate_trading(self, symbol, data, position_sizes):
        """模拟交易逻辑"""
        trades = []
        
        for i in range(min(50, len(data))):  # 模拟50次交易机会
            # 每次开仓前重新计算（因为资金可能变化）
            current_sizes = self.calculate_position_sizes(symbol)
            
            # 模拟开仓条件
            if np.random.random() > 0.7:  # 30%开仓概率
                # 计算开仓数量
                quantity = current_sizes['target_position_value'] / data[i]
                
                # 执行交易
                self.execute_trade(symbol, 'BUY', quantity, data[i], current_sizes,
                                 f"杠杆感知开仓: {current_sizes['available_leverage']}x")
                
                # 记录开仓信息
                self.positions[symbol] = {
                    'entry_price': data[i],
                    'quantity': quantity,
                    'position_data': current_sizes,
                    'entry_value': current_sizes['target_position_value']
                }
                
                # 模拟持仓和平仓
                hold_period = np.random.randint(5, 20)
                if i + hold_period < len(data):
                    exit_price = data[i + hold_period]
                    
                    # 模拟盈亏
                    if np.random.random() > 0.3:  # 70%盈利概率
                        # 盈利平仓
                        self.execute_trade(symbol, 'SELL', quantity, exit_price, current_sizes, "盈利平仓")
                        profit = (exit_price - data[i]) * quantity
                        trades.append({'profit': profit, 'position_data': current_sizes})
                    else:
                        # 止损平仓
                        self.execute_trade(symbol, 'SELL', quantity, exit_price, current_sizes, "止损平仓")
                        loss = -current_sizes['stop_loss_amount']
                        trades.append({'profit': loss, 'position_data': current_sizes})
        
        return trades

    def generate_leverage_report(self):
        """生成杠杆感知报告"""
        final_balance = self.current_balance
        total_profit = final_balance - self.initial_balance
        profit_percentage = (total_profit / self.initial_balance) * 100
        
        # 分析不同杠杆的表现
        leverage_performance = {}
        for trade in self.trade_history:
            leverage = trade.get('leverage_used', 50)
            if leverage not in leverage_performance:
                leverage_performance[leverage] = {'trades': 0, 'total_profit': 0}
            leverage_performance[leverage]['trades'] += 1
        
        report = {
            'initial_balance': self.initial_balance,
            'final_balance': final_balance,
            'total_profit': total_profit,
            'profit_percentage': profit_percentage,
            'total_trades': len(self.trade_history),
            'leverage_configuration': self.symbol_leverage,
            'leverage_performance': leverage_performance,
            'leverage_aware_calculation': True
        }
        
        logger.info(f"📊 杠杆感知回测结果:")
        logger.info(f"   • 初始资金: ${self.initial_balance:,.2f}")
        logger.info(f"   • 最终资金: ${final_balance:,.2f}")
        logger.info(f"   • 总利润: ${total_profit:,.2f} ({profit_percentage:.1f}%)")
        logger.info(f"   • 总交易: {len(self.trade_history)}次")
        logger.info(f"   • 杠杆配置: {self.symbol_leverage}")
        logger.info(f"   • 杠杆感知计算: ✅ 已实现")
        
        return report

# 运行杠杆感知回测
def main():
    # 创建测试数据
    symbols = ['BTC/USDT', 'ETH/USDT', 'ADA/USDT', 'DOT/USDT', 'AVAX/USDT', 'LINK/USDT', 'XRP/USDT', 'DOGE/USDT']
    symbol_data = {}
    
    for symbol in symbols:
        # 生成模拟价格数据
        base_price = 50000 if 'BTC' in symbol else 3000 if 'ETH' in symbol else 100
        prices = np.random.normal(base_price, base_price * 0.1, 100)
        symbol_data[symbol] = prices
    
    # 运行回测
    strategy = LeverageAwareStrategy()
    results = strategy.run_leverage_aware_backtest(symbol_data)
    report = strategy.generate_leverage_report()
    
    # 保存结果
    with open('leverage_aware_backtest.json', 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"💾 杠杆感知回测结果已保存")

if __name__ == "__main__":
    main()
