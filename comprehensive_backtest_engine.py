import logging
import pandas as pd
import numpy as np
import time
from datetime import datetime, timedelta
import random
from backtest_config import BACKTEST_CONFIG, STRATEGY_PARAMS

class ComprehensiveBacktestEngine:
    def __init__(self):
        self.setup_logging()
        self.results = []
        self.trade_log = []
        self.validation_results = {}
        
    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(f'backtest_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def generate_market_data(self, symbol, cycles=1000):
        """生成模拟市场数据"""
        self.logger.info(f"📊 生成 {symbol} 市场数据，周期: {cycles}")
        
        base_price = random.uniform(0.1, 100.0)
        data = []
        current_price = base_price
        
        for i in range(cycles):
            # 模拟市场波动
            volatility = random.uniform(*BACKTEST_CONFIG['volatility_range']) / 100
            trend_strength = random.uniform(*BACKTEST_CONFIG['trend_strength_range'])
            
            # 价格变化
            price_change = random.gauss(0, volatility) + trend_strength
            current_price = current_price * (1 + price_change)
            
            # 生成OHLC数据
            open_price = current_price
            high_price = current_price * (1 + abs(random.gauss(0, volatility/2)))
            low_price = current_price * (1 - abs(random.gauss(0, volatility/2)))
            close_price = current_price
            
            data.append({
                'symbol': symbol,
                'timestamp': datetime.now() + timedelta(minutes=i),
                'open': open_price,
                'high': high_price,
                'low': low_price,
                'close': close_price,
                'volume': random.uniform(1000, 100000)
            })
            
        return pd.DataFrame(data)
    
    def simulate_strategy_execution(self, symbol, market_data):
        """模拟策略执行"""
        self.logger.info(f"🎯 开始模拟 {symbol} 策略执行")
        
        initial_balance = 10000
        balance = initial_balance
        positions = []
        trade_count = 0
        
        for i, row in market_data.iterrows():
            current_price = row['close']
            
            # 模拟开仓条件
            if self.should_open_position(current_price, symbol):
                position_size = initial_balance * STRATEGY_PARAMS['position_size_percent'] / 100
                
                if position_size <= balance:
                    # 开仓
                    position = {
                        'symbol': symbol,
                        'entry_price': current_price,
                        'entry_time': row['timestamp'],
                        'size': position_size,
                        'position_type': 'long',  # 假设做多
                        'scaling_count': 0,
                        'max_scaling': 5,
                        'stop_loss_price': current_price * 0.98,  # 2% 止损
                        'highest_profit': 0,
                        'consolidation_timer': None
                    }
                    positions.append(position)
                    balance -= position_size
                    trade_count += 1
                    
                    self.logger.info(f"✅ {symbol} 第{trade_count}次开仓 - 价格: {current_price:.4f}, 仓位: ${position_size:.2f}")
            
            # 处理现有仓位
            self.process_existing_positions(positions, current_price, row['timestamp'])
            
            # 更新余额（平仓收益）
            balance = self.update_balance_from_closed_positions(positions, balance)
            
            # 移除已平仓的位置
            positions = [p for p in positions if not p.get('closed', False)]
        
        return {
            'symbol': symbol,
            'initial_balance': initial_balance,
            'final_balance': balance,
            'total_trades': trade_count,
            'profit_loss': balance - initial_balance,
            'return_percent': (balance - initial_balance) / initial_balance * 100
        }
    
    def should_open_position(self, current_price, symbol):
        """模拟开仓条件"""
        # 简化版开仓逻辑 - 实际应使用完整的策略条件
        volatility = random.uniform(0.01, 0.1)
        confidence = random.uniform(0.3, 0.7)
        
        return (volatility >= STRATEGY_PARAMS['volatility_threshold'] / 100 and 
                confidence >= STRATEGY_PARAMS['confidence_threshold'])
    
    def process_existing_positions(self, positions, current_price, timestamp):
        """处理现有仓位的各种退出条件"""
        for position in positions:
            if position.get('closed'):
                continue
                
            # 计算当前盈亏
            current_profit_pct = (current_price - position['entry_price']) / position['entry_price'] * 100
            current_profit_value = current_profit_pct / 100 * position['size']
            
            # 更新最高盈利
            if current_profit_value > position['highest_profit']:
                position['highest_profit'] = current_profit_value
            
            # 验证止损逻辑
            if self.check_stop_loss(position, current_price, current_profit_value):
                self.close_position(position, 'stop_loss', current_price, timestamp)
                continue
            
            # 验证追踪止盈
            if self.check_trailing_stop(position, current_profit_pct, current_price):
                self.close_position(position, 'trailing_stop', current_price, timestamp)
                continue
            
            # 验证横盘退出
            if self.check_consolidation_exit(position, timestamp):
                self.close_position(position, 'consolidation', current_price, timestamp)
                continue
            
            # 验证加仓逻辑
            self.check_scaling_opportunity(position, current_price, current_profit_pct)
    
    def check_stop_loss(self, position, current_price, current_profit_value):
        """验证止损逻辑"""
        max_loss = STRATEGY_PARAMS['max_loss_per_trade']
        current_loss = -current_profit_value if current_profit_value < 0 else 0
        
        if current_loss >= max_loss:
            self.logger.info(f"🔴 {position['symbol']} 触发金额止损: 亏损${current_loss:.2f}")
            self.validation_results.setdefault('stop_loss', []).append({
                'symbol': position['symbol'],
                'loss_amount': current_loss,
                'loss_percent': (current_price - position['entry_price']) / position['entry_price'] * 100
            })
            return True
        
        # 价格百分比止损
        if current_price <= position['stop_loss_price']:
            self.logger.info(f"🔴 {position['symbol']} 触发价格止损")
            return True
            
        return False
    
    def check_trailing_stop(self, position, current_profit_pct, current_price):
        """验证追踪止盈逻辑"""
        if current_profit_pct >= 3 and position.get('trailing_activated') is None:
            position['trailing_activated'] = True
            position['trailing_peak'] = current_price
            self.logger.info(f"🟢 {position['symbol']} 激活3%追踪止盈")
        
        if current_profit_pct >= 7 and not position.get('high_trailing_activated'):
            position['high_trailing_activated'] = True
            position['trailing_peak'] = current_price
            self.logger.info(f"🟢 {position['symbol']} 激活7%追踪止盈")
        
        # 检查回撤
        if position.get('trailing_activated') and position['trailing_peak']:
            drawdown = (position['trailing_peak'] - current_price) / position['trailing_peak'] * 100
            
            if position.get('high_trailing_activated') and drawdown >= 0.3:  # 30%回撤
                self.logger.info(f"🟡 {position['symbol']} 触发7%档位追踪止盈")
                self.validation_results.setdefault('trailing_stop', []).append({
                    'symbol': position['symbol'],
                    'peak_profit': (position['trailing_peak'] - position['entry_price']) / position['entry_price'] * 100,
                    'exit_profit': current_profit_pct,
                    'drawdown': drawdown
                })
                return True
            elif drawdown >= 0.25:  # 25%回撤
                self.logger.info(f"🟡 {position['symbol']} 触发3%档位追踪止盈")
                self.validation_results.setdefault('trailing_stop', []).append({
                    'symbol': position['symbol'],
                    'peak_profit': (position['trailing_peak'] - position['entry_price']) / position['entry_price'] * 100,
                    'exit_profit': current_profit_pct,
                    'drawdown': drawdown
                })
                return True
        
        return False
    
    def check_consolidation_exit(self, position, timestamp):
        """验证横盘退出逻辑"""
        if position['scaling_count'] >= 2:
            if position['consolidation_timer'] is None:
                position['consolidation_timer'] = timestamp
                self.logger.info(f"⏰ {position['symbol']} 启动横盘退出计时器")
            
            time_in_consolidation = timestamp - position['consolidation_timer']
            if time_in_consolidation >= timedelta(hours=1):
                self.logger.info(f"🟠 {position['symbol']} 触发横盘退出")
                self.validation_results.setdefault('consolidation_exit', []).append({
                    'symbol': position['symbol'],
                    'scaling_count': position['scaling_count'],
                    'consolidation_time': time_in_consolidation
                })
                return True
        
        return False
    
    def check_scaling_opportunity(self, position, current_price, current_profit_pct):
        """验证加仓逻辑"""
        if position['scaling_count'] < position['max_scaling']:
            scaling_interval = STRATEGY_PARAMS['scaling_intervals'][position['scaling_count']]
            
            # 检查是否达到加仓间隔
            price_change = (current_price - position['entry_price']) / position['entry_price'] * 100
            if abs(price_change) >= scaling_interval:
                scaling_amount = position['size'] * STRATEGY_PARAMS['scaling_amount_percent']
                
                # 执行加仓
                position['size'] += scaling_amount
                position['scaling_count'] += 1
                
                self.logger.info(f"📈 {position['symbol']} 第{position['scaling_count']}次加仓 - 价格: {current_price:.4f}")
                self.validation_results.setdefault('scaling', []).append({
                    'symbol': position['symbol'],
                    'scaling_count': position['scaling_count'],
                    'price_change': price_change,
                    'new_position_size': position['size']
                })
    
    def close_position(self, position, reason, current_price, timestamp):
        """平仓操作"""
        profit_pct = (current_price - position['entry_price']) / position['entry_price'] * 100
        profit_value = profit_pct / 100 * position['size']
        
        position['closed'] = True
        position['exit_price'] = current_price
        position['exit_time'] = timestamp
        position['exit_reason'] = reason
        position['profit_pct'] = profit_pct
        position['profit_value'] = profit_value
        
        self.logger.info(f"🔚 {position['symbol']} 平仓 - 原因: {reason}, 盈亏: {profit_pct:.2f}%")
        
        # 记录交易
        self.trade_log.append({
            'symbol': position['symbol'],
            'entry_price': position['entry_price'],
            'exit_price': current_price,
            'entry_time': position['entry_time'],
            'exit_time': timestamp,
            'size': position['size'],
            'profit_pct': profit_pct,
            'profit_value': profit_value,
            'exit_reason': reason,
            'scaling_count': position['scaling_count']
        })
    
    def update_balance_from_closed_positions(self, positions, balance):
        """从已平仓位置更新余额"""
        for position in positions:
            if position.get('closed') and not position.get('balance_updated'):
                balance += position['size'] + position['profit_value']
                position['balance_updated'] = True
        return balance
    
    def run_comprehensive_backtest(self):
        """运行全面回测"""
        self.logger.info("🚀 开始全面回测验证")
        start_time = time.time()
        
        for symbol in BACKTEST_CONFIG['coins_to_test']:
            self.logger.info(f"🔍 测试币种: {symbol}")
            
            # 生成市场数据
            market_data = self.generate_market_data(symbol, 1000)
            
            # 运行策略
            result = self.simulate_strategy_execution(symbol, market_data)
            self.results.append(result)
            
            self.logger.info(f"📊 {symbol} 回测完成: {result['total_trades']} 次交易, 收益: {result['profit_loss']:.2f}")
        
        # 生成报告
        self.generate_comprehensive_report()
        
        elapsed_time = time.time() - start_time
        self.logger.info(f"✅ 全面回测完成! 耗时: {elapsed_time:.2f}秒")
    
    def generate_comprehensive_report(self):
        """生成详细回测报告"""
        self.logger.info("\n" + "="*80)
        self.logger.info("📊 全面回测验证报告")
        self.logger.info("="*80)
        
        # 总体表现
        total_trades = sum(r['total_trades'] for r in self.results)
        total_profit = sum(r['profit_loss'] for r in self.results)
        avg_return = total_profit / len(self.results)
        
        self.logger.info(f"💰 总体表现:")
        self.logger.info(f"  总交易次数: {total_trades}")
        self.logger.info(f"  总盈亏: ${total_profit:.2f}")
        self.logger.info(f"  平均收益: ${avg_return:.2f}")
        
        # 验证结果汇总
        self.logger.info(f"\n🔍 策略逻辑验证结果:")
        
        for validation_type, events in self.validation_results.items():
            self.logger.info(f"  {validation_type}: {len(events)} 次触发")
            
            if events:
                # 显示一些统计信息
                if validation_type == 'stop_loss':
                    avg_loss = sum(e['loss_amount'] for e in events) / len(events)
                    self.logger.info(f"    平均亏损: ${avg_loss:.2f}")
                
                elif validation_type == 'trailing_stop':
                    avg_profit = sum(e['exit_profit'] for e in events) / len(events)
                    self.logger.info(f"    平均止盈: {avg_profit:.2f}%")
                
                elif validation_type == 'scaling':
                    avg_scaling = sum(e['scaling_count'] for e in events) / len(events)
                    self.logger.info(f"    平均加仓次数: {avg_scaling:.1f}")
        
        # 保存详细结果
        self.save_detailed_results()
    
    def save_detailed_results(self):
        """保存详细结果到文件"""
        # 保存交易记录
        trades_df = pd.DataFrame(self.trade_log)
        trades_df.to_csv('detailed_trade_log.csv', index=False)
        
        # 保存验证结果
        validation_df = pd.DataFrame([
            {'validation_type': k, 'count': len(v), 'details': str(v[:3])}  # 只保存前3个详情
            for k, v in self.validation_results.items()
        ])
        validation_df.to_csv('validation_results.csv', index=False)
        
        # 保存总体结果
        results_df = pd.DataFrame(self.results)
        results_df.to_csv('backtest_results.csv', index=False)
        
        self.logger.info("💾 详细结果已保存到CSV文件")

if __name__ == "__main__":
    engine = ComprehensiveBacktestEngine()
    engine.run_comprehensive_backtest()
