import logging
import pandas as pd
import numpy as np
from datetime import datetime
import random

class DynamicConsolidationTest:
    def __init__(self):
        self.setup_logging()
    
    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(f'dynamic_consolidation_test_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def test_dynamic_approaches(self):
        """测试不同的横盘退出策略"""
        self.logger.info("🔬 测试动态横盘退出策略")
        
        strategies = [
            {'name': '固定1小时', 'type': 'fixed', 'hours': 1},
            {'name': '固定3小时', 'type': 'fixed', 'hours': 3},
            {'name': '固定6小时', 'type': 'fixed', 'hours': 6},
            {'name': '基于波动率', 'type': 'volatility_based', 'multiplier': 2},
            {'name': '基于加仓次数', 'type': 'scaling_based', 'base_hours': 2},
            {'name': '渐进式', 'type': 'progressive', 'base_hours': 1}
        ]
        
        results = []
        for strategy in strategies:
            self.logger.info(f"🔄 测试策略: {strategy['name']}")
            result = self.test_strategy(strategy)
            result.update(strategy)
            results.append(result)
        
        self.generate_strategy_comparison(results)
    
    def test_strategy(self, strategy):
        """测试单个策略"""
        initial_balance = 10000
        balance = initial_balance
        trade_log = []
        
        for i in range(500):  # 500次交易
            entry_price = random.uniform(10, 100)
            position_size = initial_balance * 0.005
            
            prices = self.generate_realistic_price_path(entry_price)
            
            trade_result = self.manage_trade_with_strategy(
                entry_price, position_size, prices, strategy
            )
            
            balance += trade_result['profit']
            trade_log.append(trade_result)
        
        # 分析结果
        df = pd.DataFrame(trade_log)
        return self.analyze_trade_results(df, initial_balance, balance)
    
    def get_consolidation_time(self, strategy, scaling_count, volatility, current_profit_pct):
        """根据策略类型获取横盘退出时间"""
        if strategy['type'] == 'fixed':
            return strategy['hours']
        
        elif strategy['type'] == 'volatility_based':
            # 波动率越高，给更多时间
            base_time = 2  # 基础2小时
            volatility_multiplier = 1 + (volatility * 10)  # 波动率放大
            return base_time * volatility_multiplier * strategy.get('multiplier', 1)
        
        elif strategy['type'] == 'scaling_based':
            # 加仓次数越多，给更多时间（因为投入更多）
            base_hours = strategy.get('base_hours', 2)
            return base_hours * (1 + scaling_count * 0.5)  # 每次加仓增加0.5倍时间
        
        elif strategy['type'] == 'progressive':
            # 盈利越多，给更多时间
            base_hours = strategy.get('base_hours', 1)
            profit_multiplier = 1 + (current_profit_pct / 10)  # 每1%盈利增加0.1倍时间
            return base_hours * profit_multiplier
        
        return 2  # 默认2小时
    
    def manage_trade_with_strategy(self, entry_price, position_size, prices, strategy):
        """使用指定策略管理交易"""
        position = {
            'entry_price': entry_price,
            'size': position_size,
            'scaling_count': random.randint(0, 4),
            'total_invested': position_size,
            'stop_loss_price': entry_price * 0.98,
            'trailing_activated': False,
            'high_trailing_activated': False,
            'trailing_peak': entry_price,
            'consolidation_timer': None,
            'max_profit': 0,
            'volatility': random.uniform(0.01, 0.1)  # 模拟波动率
        }
        
        for i, price in enumerate(prices):
            current_profit = (price - entry_price) / entry_price * position_size
            current_profit_pct = (price - entry_price) / entry_price * 100
            
            # 更新最大盈利
            if current_profit > position['max_profit']:
                position['max_profit'] = current_profit
            
            # 检查止损
            if current_profit <= -100 or price <= position['stop_loss_price']:
                return {
                    'profit': current_profit,
                    'exit_reason': 'stop_loss',
                    'holding_period': i,
                    'max_profit_reached': position['max_profit'],
                    'strategy': strategy['name']
                }
            
            # 检查追踪止盈
            if self.check_trailing_stop(position, price, current_profit_pct):
                return {
                    'profit': current_profit,
                    'exit_reason': 'trailing_stop',
                    'holding_period': i,
                    'max_profit_reached': position['max_profit'],
                    'strategy': strategy['name']
                }
            
            # 检查横盘退出 - 使用动态时间
            if position['scaling_count'] >= 2:
                if position['consolidation_timer'] is None:
                    position['consolidation_timer'] = i
                
                time_in_consolidation = i - position['consolidation_timer']
                time_in_hours = time_in_consolidation / 60
                
                # 获取动态横盘退出时间
                consolidation_hours = self.get_consolidation_time(
                    strategy, 
                    position['scaling_count'],
                    position['volatility'],
                    current_profit_pct
                )
                
                if time_in_hours >= consolidation_hours and current_profit > 0:
                    return {
                        'profit': current_profit,
                        'exit_reason': 'consolidation',
                        'holding_period': i,
                        'max_profit_reached': position['max_profit'],
                        'strategy': strategy['name'],
                        'consolidation_hours_used': consolidation_hours
                    }
        
        final_profit = (prices[-1] - entry_price) / entry_price * position_size
        return {
            'profit': final_profit,
            'exit_reason': 'time_exit',
            'holding_period': len(prices),
            'max_profit_reached': position['max_profit'],
            'strategy': strategy['name']
        }
    
    def check_trailing_stop(self, position, price, current_profit_pct):
        """检查追踪止盈"""
        if current_profit_pct >= 3 and not position['trailing_activated']:
            position['trailing_activated'] = True
            position['trailing_peak'] = price
        
        if current_profit_pct >= 7 and not position['high_trailing_activated']:
            position['high_trailing_activated'] = True
            position['trailing_peak'] = price
        
        if position['trailing_activated'] and position['trailing_peak']:
            drawdown = (position['trailing_peak'] - price) / position['trailing_peak'] * 100
            
            if position['high_trailing_activated'] and drawdown >= 30:
                return True
            elif drawdown >= 25:
                return True
        
        return False
    
    def generate_realistic_price_path(self, entry_price):
        """生成真实价格路径"""
        # 简化的价格生成，专注于测试横盘退出逻辑
        will_win = random.random() < 0.44
        periods = random.randint(100, 500)
        
        prices = [entry_price]
        current = entry_price
        
        if will_win:
            # 盈利路径，可能包含整理期
            for i in range(periods):
                if i < periods * 0.3:  # 前30%时间整理
                    movement = random.gauss(0, 0.001)
                else:  # 后70%时间趋势
                    movement = random.gauss(0.0005, 0.0015)
                current = max(0.001, current * (1 + movement))
                prices.append(current)
        else:
            # 亏损路径
            for i in range(periods):
                movement = random.gauss(-0.0002, 0.001)
                current = max(0.001, current * (1 + movement))
                prices.append(current)
        
        return prices
    
    def analyze_trade_results(self, df, initial_balance, final_balance):
        """分析交易结果"""
        total_trades = len(df)
        winning_trades = len(df[df['profit'] > 0])
        losing_trades = len(df[df['profit'] < 0])
        win_rate = (winning_trades / total_trades) * 100
        total_profit = df['profit'].sum()
        
        consolidation_exits = len(df[df['exit_reason'] == 'consolidation'])
        consolidation_ratio = (consolidation_exits / total_trades) * 100
        
        avg_win = df[df['profit'] > 0]['profit'].mean() if winning_trades > 0 else 0
        avg_loss = df[df['profit'] < 0]['profit'].mean() if losing_trades > 0 else 0
        profit_factor = abs(avg_win / avg_loss) if avg_loss != 0 else float('inf')
        
        return {
            'total_trades': total_trades,
            'win_rate': win_rate,
            'total_profit': total_profit,
            'return_percent': (total_profit / initial_balance) * 100,
            'final_balance': final_balance,
            'consolidation_ratio': consolidation_ratio,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'profit_factor': profit_factor,
            'consolidation_exits': consolidation_exits,
            'stop_loss_exits': len(df[df['exit_reason'] == 'stop_loss']),
            'trailing_stop_exits': len(df[df['exit_reason'] == 'trailing_stop'])
        }
    
    def generate_strategy_comparison(self, results):
        """生成策略对比报告"""
        self.logger.info("\n" + "="*80)
        self.logger.info("🏆 动态横盘退出策略对比报告")
        self.logger.info("="*80)
        
        results_df = pd.DataFrame(results)
        results_df = results_df.sort_values('return_percent', ascending=False)
        
        for _, result in results_df.iterrows():
            self.logger.info(f"\n🔧 策略: {result['name']}")
            self.logger.info(f"💰 总收益: {result['return_percent']:.2f}%")
            self.logger.info(f"🎯 胜率: {result['win_rate']:.1f}%")
            self.logger.info(f"📈 盈亏比: {result['profit_factor']:.2f}")
            self.logger.info(f"�� 横盘退出比例: {result['consolidation_ratio']:.1f}%")
            self.logger.info(f"💵 平均盈利: ${result['avg_win']:.2f}")
        
        best_strategy = results_df.iloc[0]
        self.logger.info(f"\n🎉 最佳策略: {best_strategy['name']}")
        self.logger.info(f"🚀 最佳收益: {best_strategy['return_percent']:.2f}%")
        
        # 保存结果
        results_df.to_csv('dynamic_consolidation_strategies.csv', index=False)
        self.logger.info("💾 策略对比结果已保存")

if __name__ == "__main__":
    tester = DynamicConsolidationTest()
    tester.test_dynamic_approaches()
