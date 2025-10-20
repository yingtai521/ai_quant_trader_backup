import logging
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

class ConsolidationTimeTest:
    def __init__(self):
        self.setup_logging()
        self.test_results = []
    
    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(f'consolidation_test_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def test_different_consolidation_times(self, consolidation_hours_list):
        """测试不同的横盘退出时间"""
        self.logger.info("🔬 开始横盘退出时间测试")
        
        for consolidation_hours in consolidation_hours_list:
            self.logger.info(f"⏰ 测试横盘退出时间: {consolidation_hours}小时")
            
            result = self.run_backtest_with_consolidation(consolidation_hours)
            result['consolidation_hours'] = consolidation_hours
            self.test_results.append(result)
        
        # 生成对比报告
        self.generate_comparison_report()
    
    def run_backtest_with_consolidation(self, consolidation_hours):
        """使用指定横盘退出时间运行回测"""
        initial_balance = 10000
        balance = initial_balance
        trade_log = []
        
        # 模拟1000次交易
        for i in range(1000):
            entry_price = random.uniform(10, 100)
            position_size = initial_balance * 0.005  # 0.5%
            
            # 模拟价格走势 - 更真实的市场行为
            prices = self.generate_price_path(entry_price)
            
            # 模拟交易管理
            trade_result = self.manage_trade(
                entry_price, position_size, prices, consolidation_hours
            )
            
            balance += trade_result['profit']
            trade_log.append(trade_result)
        
        # 分析结果
        df = pd.DataFrame(trade_log)
        total_trades = len(df)
        winning_trades = len(df[df['profit'] > 0])
        losing_trades = len(df[df['profit'] < 0])
        win_rate = (winning_trades / total_trades) * 100
        total_profit = df['profit'].sum()
        
        # 退出原因分析
        consolidation_exits = len(df[df['exit_reason'] == 'consolidation'])
        stop_loss_exits = len(df[df['exit_reason'] == 'stop_loss'])
        trailing_stop_exits = len(df[df['exit_reason'] == 'trailing_stop'])
        
        consolidation_ratio = (consolidation_exits / total_trades) * 100
        
        return {
            'consolidation_hours': consolidation_hours,
            'total_trades': total_trades,
            'win_rate': win_rate,
            'total_profit': total_profit,
            'final_balance': balance,
            'return_percent': (total_profit / initial_balance) * 100,
            'consolidation_exits': consolidation_exits,
            'stop_loss_exits': stop_loss_exits,
            'trailing_stop_exits': trailing_stop_exits,
            'consolidation_ratio': consolidation_ratio,
            'avg_profit': df['profit'].mean(),
            'avg_win': df[df['profit'] > 0]['profit'].mean() if winning_trades > 0 else 0,
            'avg_loss': df[df['profit'] < 0]['profit'].mean() if losing_trades > 0 else 0,
            'profit_factor': abs(df[df['profit'] > 0]['profit'].mean() / df[df['profit'] < 0]['profit'].mean()) if losing_trades > 0 else float('inf')
        }
    
    def generate_price_path(self, entry_price):
        """生成更真实的价格路径"""
        prices = [entry_price]
        current_price = entry_price
        
        # 决定这次交易是盈利还是亏损
        will_win = random.random() < 0.44  # 44%胜率，符合策略特征
        
        if will_win:
            # 盈利路径 - 可能有横盘整理期
            final_profit = random.uniform(2, 10)  # 2%-10%最终盈利
            final_price = entry_price * (1 + final_profit / 100)
            
            # 模拟价格路径 - 包含整理和突破
            for i in range(200):  # 200个时间单位
                if i < 50:  # 前50期：横盘整理
                    movement = random.gauss(0, 0.001)
                elif i < 100:  # 中间50期：缓慢上涨
                    movement = random.gauss(0.0005, 0.001)
                else:  # 后100期：加速上涨
                    movement = random.gauss(0.001, 0.002)
                
                current_price = max(0.001, current_price * (1 + movement))
                prices.append(current_price)
            
            # 调整最终价格到目标
            prices[-1] = final_price
            
        else:
            # 亏损路径 - 直接下跌或震荡下跌
            final_loss = random.uniform(1, 3)  # 1%-3%亏损
            final_price = entry_price * (1 - final_loss / 100)
            
            for i in range(100):  # 100个时间单位
                movement = random.gauss(-0.0003, 0.001)
                current_price = max(0.001, current_price * (1 + movement))
                prices.append(current_price)
            
            prices[-1] = final_price
        
        return prices
    
    def manage_trade(self, entry_price, position_size, prices, consolidation_hours):
        """管理单次交易"""
        position = {
            'entry_price': entry_price,
            'size': position_size,
            'scaling_count': random.randint(0, 3),  # 随机加仓次数
            'total_invested': position_size,
            'stop_loss_price': entry_price * 0.98,
            'trailing_activated': False,
            'high_trailing_activated': False,
            'trailing_peak': entry_price,
            'consolidation_timer': None,
            'max_profit': 0
        }
        
        for i, price in enumerate(prices):
            current_profit = (price - entry_price) / entry_price * position_size
            current_profit_pct = (price - entry_price) / entry_price * 100
            
            # 更新最大盈利
            if current_profit > position['max_profit']:
                position['max_profit'] = current_profit
            
            # 检查止损
            if current_profit <= -100:  # $100止损
                return {
                    'profit': current_profit,
                    'exit_reason': 'stop_loss',
                    'holding_period': i,
                    'max_profit_reached': position['max_profit']
                }
            
            if price <= position['stop_loss_price']:
                return {
                    'profit': current_profit,
                    'exit_reason': 'stop_loss',
                    'holding_period': i,
                    'max_profit_reached': position['max_profit']
                }
            
            # 检查追踪止盈
            if current_profit_pct >= 3 and not position['trailing_activated']:
                position['trailing_activated'] = True
                position['trailing_peak'] = price
            
            if current_profit_pct >= 7 and not position['high_trailing_activated']:
                position['high_trailing_activated'] = True
                position['trailing_peak'] = price
            
            if position['trailing_activated'] and position['trailing_peak']:
                drawdown = (position['trailing_peak'] - price) / position['trailing_peak'] * 100
                
                if position['high_trailing_activated'] and drawdown >= 30:
                    return {
                        'profit': current_profit,
                        'exit_reason': 'trailing_stop',
                        'holding_period': i,
                        'max_profit_reached': position['max_profit']
                    }
                elif drawdown >= 25:
                    return {
                        'profit': current_profit,
                        'exit_reason': 'trailing_stop',
                        'holding_period': i,
                        'max_profit_reached': position['max_profit']
                    }
            
            # 检查横盘退出 - 使用传入的时间参数
            if position['scaling_count'] >= 2:
                if position['consolidation_timer'] is None:
                    position['consolidation_timer'] = i  # 用索引模拟时间
                
                time_in_consolidation = i - position['consolidation_timer']
                # 将时间索引转换为小时（假设每个索引=1分钟）
                time_in_hours = time_in_consolidation / 60
                
                if time_in_hours >= consolidation_hours and current_profit > 0:
                    return {
                        'profit': current_profit,
                        'exit_reason': 'consolidation',
                        'holding_period': i,
                        'max_profit_reached': position['max_profit']
                    }
        
        # 如果循环结束，使用最终价格
        final_profit = (prices[-1] - entry_price) / entry_price * position_size
        return {
            'profit': final_profit,
            'exit_reason': 'time_exit',
            'holding_period': len(prices),
            'max_profit_reached': position['max_profit']
        }
    
    def generate_comparison_report(self):
        """生成对比报告"""
        self.logger.info("\n" + "="*80)
        self.logger.info("📊 横盘退出时间对比报告")
        self.logger.info("="*80)
        
        results_df = pd.DataFrame(self.test_results)
        
        # 按总收益排序
        results_df = results_df.sort_values('return_percent', ascending=False)
        
        for _, result in results_df.iterrows():
            self.logger.info(f"\n⏰ 横盘退出时间: {result['consolidation_hours']}小时")
            self.logger.info(f"💰 总收益: {result['return_percent']:.2f}%")
            self.logger.info(f"🎯 胜率: {result['win_rate']:.1f}%")
            self.logger.info(f"📈 盈亏比: {result['profit_factor']:.2f}")
            self.logger.info(f"🔚 横盘退出比例: {result['consolidation_ratio']:.1f}%")
            self.logger.info(f"📊 交易次数: {result['total_trades']}")
            self.logger.info(f"💵 平均盈利: ${result['avg_win']:.2f}")
            self.logger.info(f"💸 平均亏损: ${result['avg_loss']:.2f}")
        
        # 找出最佳参数
        best_result = results_df.iloc[0]
        self.logger.info(f"\n🏆 最佳参数: {best_result['consolidation_hours']}小时")
        self.logger.info(f"🎯 最佳收益: {best_result['return_percent']:.2f}%")
        
        # 保存详细结果
        results_df.to_csv('consolidation_time_comparison.csv', index=False)
        self.logger.info("💾 详细对比结果已保存到 consolidation_time_comparison.csv")

if __name__ == "__main__":
    # 测试不同的横盘退出时间
    consolidation_times = [1, 2, 3, 4, 6, 8]  # 小时
    tester = ConsolidationTimeTest()
    tester.test_different_consolidation_times(consolidation_times)
