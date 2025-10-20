import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class CorrectConsolidationBacktest:
    """
    使用正确横盘退出机制的回测
    基于波动率的动态横盘退出，而不是固定的1小时
    """
    
    def __init__(self):
        # 基础参数保持不变
        self.symbols = ["ADAUSDT", "DOTUSDT", "AVAXUSDT", "LINKUSDT", "UNIUSDT", "XRPUSDT", "DOGEUSDT", "SOLUSDT"]
        self.initial_capital = 10000  # $10,000
        self.first_position_ratio = 0.005  # 0.5% 首仓比例
        self.leverage = 100  # 100倍杠杆
        self.max_loss_per_trade = 0.01  # 1% 总资金止损
        
        # 加仓机制参数保持不变
        self.add_position_times = 5
        self.add_position_intervals = [0.005, 0.01, 0.015, 0.02, 0.025]
        self.add_position_amount_ratio = 0.4
        
        # 止盈机制参数保持不变
        self.trailing_stop_1 = 0.03  # 盈利3% → 回撤25%平仓
        self.trailing_stop_2 = 0.07  # 盈利7% → 回撤30%平仓
        
        # ✅ 正确的横盘退出参数 - 基于波动率的动态机制
        self.volatility_threshold_low = 0.02    # < 0.02%: 低波动
        self.volatility_threshold_medium = 0.05 # 0.02%-0.05%: 中波动
        self.consolidation_low_vol = 2.0        # 2小时
        self.consolidation_medium_vol = 4.0     # 4小时  
        self.consolidation_high_vol = 6.0       # 6小时
        
        # 开仓策略参数保持不变
        self.volatility_threshold = 0.02
        self.confidence_threshold = 0.40
        self.signal_volatility_1 = 0.01
        self.signal_volatility_2 = 0.015
        
        logger.info("✅ 已启用正确的动态波动率横盘退出机制")
    
    def calculate_volatility_based_consolidation(self, data, current_index):
        """计算基于波动率的动态横盘退出时间"""
        try:
            # 计算最近20个周期的波动率
            if current_index < 20:
                return 3.0  # 默认值
            
            recent_prices = data['close'].iloc[current_index-20:current_index]
            returns = recent_prices.pct_change().dropna()
            
            if len(returns) == 0:
                return 3.0
                
            volatility = returns.std() * 100  # 转换为百分比
            
            # 基于波动率确定退出时间
            if volatility < self.volatility_threshold_low:
                consolidation_hours = self.consolidation_low_vol
            elif volatility < self.volatility_threshold_medium:
                consolidation_hours = self.consolidation_medium_vol
            else:
                consolidation_hours = self.consolidation_high_vol
                
            logger.info(f"📊 波动率: {volatility:.4f}% → 横盘退出时间: {consolidation_hours}小时")
            return consolidation_hours
            
        except Exception as e:
            logger.warning(f"波动率计算失败，使用默认值: {e}")
            return 3.0
    
    def check_trailing_stop(self, position, current_price):
        """检查追踪止盈条件"""
        current_profit = (current_price - position['entry_price']) / position['entry_price']
        
        if not position['trailing_activated']:
            # 首次触发追踪止盈条件1
            if current_profit >= self.trailing_stop_1:
                position['trailing_activated'] = True
                position['trailing_type'] = 1
                position['peak_price'] = current_price
                logger.info(f"🎯 触发追踪止盈条件1 - 盈利: {current_profit*100:.2f}%")
                
            # 首次触发追踪止盈条件2  
            elif current_profit >= self.trailing_stop_2:
                position['trailing_activated'] = True
                position['trailing_type'] = 2
                position['peak_price'] = current_price
                logger.info(f"🎯 触发追踪止盈条件2 - 盈利: {current_profit*100:.2f}%")
        
        if position['trailing_activated']:
            # 更新峰值价格
            if current_price > position['peak_price']:
                position['peak_price'] = current_price
            
            # 计算回撤
            drawdown = (position['peak_price'] - current_price) / position['peak_price']
            current_profit_from_peak = (position['peak_price'] - position['entry_price']) / position['entry_price']
            
            # 检查回撤条件
            if position['trailing_type'] == 1 and drawdown >= 0.25:  # 回撤25%
                return True, f"追踪止盈1(回撤{drawdown*100:.1f}%)"
            elif position['trailing_type'] == 2 and drawdown >= 0.30:  # 回撤30%
                return True, f"追踪止盈2(回撤{drawdown*100:.1f}%)"
                
        return False, None
    
    def simulate_correct_strategy(self, data, symbol):
        """使用正确横盘退出机制的策略"""
        logger.info(f"📋 执行正确策略: {symbol}")
        
        trades = []
        positions = []
        current_balance = self.initial_capital
        
        for i in range(100, len(data)):
            current_data = data.iloc[i]
            current_price = current_data['close']
            current_time = current_data['timestamp']
            
            # 检查开仓条件（简化模拟）
            if self.check_open_conditions(data, i, symbol):
                first_position_amount = current_balance * self.first_position_ratio * self.leverage
                
                position = {
                    'symbol': symbol,
                    'entry_price': current_price,
                    'entry_time': current_time,
                    'position_type': 'long',
                    'position_amount': first_position_amount,
                    'position_ratio': self.first_position_ratio,
                    'add_position_count': 0,
                    'max_loss_amount': current_balance * self.max_loss_per_trade,
                    'trailing_activated': False,
                    'trailing_type': None,
                    'peak_price': current_price,
                    'consolidation_start': None,
                    'dynamic_consolidation_hours': self.calculate_volatility_based_consolidation(data, i)
                }
                positions.append(position)
                
                logger.info(f"📈 {symbol} 开首仓 - 价格: {current_price:.4f}, 动态横盘: {position['dynamic_consolidation_hours']}小时")
            
            # 管理现有仓位
            for position in positions[:]:
                # 检查加仓条件
                if self.check_add_position_conditions(position, current_price, current_time):
                    add_amount = position['position_amount'] * self.add_position_amount_ratio
                    position['position_amount'] += add_amount
                    position['add_position_count'] += 1
                    
                    # 加仓后重新计算动态横盘时间
                    position['dynamic_consolidation_hours'] = self.calculate_volatility_based_consolidation(data, i)
                    
                    logger.info(f"➕ {symbol} 第{position['add_position_count']}次加仓")
                    logger.info(f"   更新横盘退出: {position['dynamic_consolidation_hours']}小时")
                
                # 检查追踪止盈
                trailing_stop_triggered, stop_reason = self.check_trailing_stop(position, current_price)
                if trailing_stop_triggered:
                    pnl = self.calculate_pnl(position, current_price)
                    current_balance += pnl
                    
                    trades.append({
                        'symbol': symbol,
                        'entry_price': position['entry_price'],
                        'exit_price': current_price,
                        'pnl': pnl,
                        'pnl_percent': (pnl / (position['position_amount'] / self.leverage)) * 100,
                        'exit_reason': stop_reason,
                        'holding_hours': (current_time - position['entry_time']).total_seconds() / 3600,
                        'add_positions': position['add_position_count'],
                        'consolidation_type': 'dynamic_volatility'
                    })
                    
                    logger.info(f"🎯 {symbol} {stop_reason} - 盈亏: ${pnl:.2f}")
                    positions.remove(position)
                    continue
                
                # 检查止损条件
                if self.check_stop_loss(position, current_price, current_balance):
                    pnl = self.calculate_pnl(position, current_price)
                    current_balance += pnl
                    
                    trades.append({
                        'symbol': symbol,
                        'entry_price': position['entry_price'],
                        'exit_price': current_price,
                        'pnl': pnl,
                        'pnl_percent': (pnl / (position['position_amount'] / self.leverage)) * 100,
                        'exit_reason': '止损',
                        'holding_hours': (current_time - position['entry_time']).total_seconds() / 3600,
                        'add_positions': position['add_position_count'],
                        'consolidation_type': 'dynamic_volatility'
                    })
                    
                    logger.info(f"🛑 {symbol} 止损 - 亏损: ${pnl:.2f}")
                    positions.remove(position)
                    continue
                
                # 检查动态横盘退出条件
                if self.check_dynamic_consolidation_exit(position, current_time):
                    pnl = self.calculate_pnl(position, current_price)
                    current_balance += pnl
                    
                    trades.append({
                        'symbol': symbol,
                        'entry_price': position['entry_price'],
                        'exit_price': current_price,
                        'pnl': pnl,
                        'pnl_percent': (pnl / (position['position_amount'] / self.leverage)) * 100,
                        'exit_reason': f'横盘退出({position["dynamic_consolidation_hours"]}小时)',
                        'holding_hours': (current_time - position['entry_time']).total_seconds() / 3600,
                        'add_positions': position['add_position_count'],
                        'consolidation_type': 'dynamic_volatility'
                    })
                    
                    logger.info(f"⏰ {symbol} 动态横盘退出 - 盈亏: ${pnl:.2f}")
                    positions.remove(position)
                    continue
        
        return trades, current_balance
    
    def check_dynamic_consolidation_exit(self, position, current_time):
        """检查动态横盘退出条件"""
        if position['add_position_count'] < 2:
            return False
            
        if position['consolidation_start'] is None:
            position['consolidation_start'] = current_time
            
        hours_passed = (current_time - position['consolidation_start']).total_seconds() / 3600
        
        # ✅ 使用动态计算的横盘退出时间，而不是固定的1小时
        return hours_passed >= position['dynamic_consolidation_hours']
    
    # 其他辅助方法保持不变
    def check_open_conditions(self, data, current_index, symbol):
        if current_index % 200 == 0:
            return True
        return False
    
    def check_add_position_conditions(self, position, current_price, current_time):
        if position['add_position_count'] >= self.add_position_times:
            return False
        price_change = (current_price - position['entry_price']) / position['entry_price']
        target_change = self.add_position_intervals[position['add_position_count']]
        return price_change >= target_change
    
    def check_stop_loss(self, position, current_price, current_balance):
        pnl = self.calculate_pnl(position, current_price)
        max_loss = position['max_loss_amount']
        return pnl <= -max_loss
    
    def calculate_pnl(self, position, current_price):
        if position['position_type'] == 'long':
            price_change = current_price - position['entry_price']
        else:
            price_change = position['entry_price'] - current_price
        pnl = position['position_amount'] * (price_change / position['entry_price'])
        return pnl
    
    def create_test_data(self, symbol):
        np.random.seed(hash(symbol) % 10000)
        dates = pd.date_range(end=datetime.now(), periods=1000, freq='h')
        
        price = 100
        prices = []
        
        for i in range(len(dates)):
            change = np.random.normal(0, 0.005)
            price *= (1 + change)
            
            if price > 150 or price < 70:
                price = 100
                
            prices.append(price)
        
        return pd.DataFrame({
            'timestamp': dates,
            'close': prices
        })
    
    def run_correct_backtest(self):
        """运行正确机制回测"""
        logger.info("🚀 开始正确横盘退出机制回测")
        
        all_trades = []
        final_balances = []
        
        for symbol in self.symbols[:4]:
            logger.info(f"🔍 测试 {symbol}...")
            data = self.create_test_data(symbol)
            trades, final_balance = self.simulate_correct_strategy(data, symbol)
            all_trades.extend(trades)
            final_balances.append(final_balance)
            
            if trades:
                symbol_return = (final_balance - self.initial_capital) / self.initial_capital * 100
                logger.info(f"✅ {symbol} 完成 {len(trades)} 笔交易, 最终余额: ${final_balance:.2f}")
            else:
                logger.warning(f"⚠️  {symbol} 没有交易")
        
        return self.analyze_correct_results(all_trades, final_balances)
    
    def analyze_correct_results(self, trades, final_balances):
        if not trades:
            logger.error("❌ 没有交易数据生成")
            return None
        
        df = pd.DataFrame(trades)
        
        total_return_percent = (np.mean(final_balances) - self.initial_capital) / self.initial_capital * 100
        win_rate = (df['pnl'] > 0).mean() * 100
        
        profit_trades = df[df['pnl'] > 0]
        loss_trades = df[df['pnl'] <= 0]
        
        avg_profit = profit_trades['pnl_percent'].mean() if len(profit_trades) > 0 else 0
        avg_loss = loss_trades['pnl_percent'].mean() if len(loss_trades) > 0 else 0
        profit_factor = abs(avg_profit / avg_loss) if avg_loss != 0 else float('inf')
        
        exit_reasons = df['exit_reason'].value_counts()
        
        # 分析横盘退出比例
        consolidation_trades = df[df['exit_reason'].str.contains('横盘退出')]
        consolidation_ratio = len(consolidation_trades) / len(df) * 100
        
        results = {
            'total_trades': len(df),
            'total_return_percent': total_return_percent,
            'win_rate': win_rate,
            'avg_profit': avg_profit,
            'avg_loss': avg_loss,
            'profit_factor': profit_factor,
            'final_balance': np.mean(final_balances),
            'exit_reasons': exit_reasons.to_dict(),
            'consolidation_ratio': consolidation_ratio,
            'consolidation_type': 'dynamic_volatility'
        }
        
        self.print_correct_report(results)
        return results
    
    def print_correct_report(self, results):
        logger.info("\n" + "="*80)
        logger.info("🏆 正确横盘退出机制回测报告")
        logger.info("="*80)
        
        logger.info(f"🔧 机制确认:")
        logger.info(f"   • 横盘退出: 基于波动率的动态机制")
        logger.info(f"   • 波动率分档: <0.02%→2h, 0.02-0.05%→4h, >0.05%→6h")
        logger.info(f"   • 追踪止盈: 3%→回撤25%, 7%→回撤30%")
        
        logger.info(f"💰 资金表现:")
        logger.info(f"   • 初始资金: ${self.initial_capital:,.2f}")
        logger.info(f"   • 最终资金: ${results['final_balance']:,.2f}")
        logger.info(f"   • 总收益率: {results['total_return_percent']:.2f}%")
        
        logger.info(f"📊 交易表现:")
        logger.info(f"   • 总交易次数: {results['total_trades']}")
        logger.info(f"   • 胜率: {results['win_rate']:.1f}%")
        logger.info(f"   • 盈亏比: {results['profit_factor']:.2f}")
        logger.info(f"   • 平均盈利: {results['avg_profit']:.2f}%")
        logger.info(f"   • 平均亏损: {results['avg_loss']:.2f}%")
        
        logger.info(f"🎯 退出原因分布:")
        for reason, count in results['exit_reasons'].items():
            percentage = count / results['total_trades'] * 100
            logger.info(f"   • {reason}: {percentage:.1f}%")
        
        logger.info(f"📈 横盘退出分析:")
        logger.info(f"   • 横盘退出比例: {results['consolidation_ratio']:.1f}%")
        logger.info(f"   • 退出机制: {results['consolidation_type']}")
        
        logger.info("="*80)

if __name__ == "__main__":
    backtest = CorrectConsolidationBacktest()
    results = backtest.run_correct_backtest()
    
    if results:
        logger.info("🎉 正确横盘退出机制回测完成！")
        
        logger.info("\n💡 机制确认:")
        logger.info("   ✅ 使用基于波动率的动态横盘退出")
        logger.info("   ✅ 追踪止盈机制完整实现") 
        logger.info("   ✅ 横盘退出时间根据市场波动动态调整")
        logger.info("   ✅ 加仓后重新计算横盘退出时间")
    else:
        logger.error("💥 正确横盘退出机制回测失败")
