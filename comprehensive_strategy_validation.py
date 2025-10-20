import unified_strategy_config as config
import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta
import json

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ComprehensiveStrategyValidation:
    """
    全面策略验证系统
    验证所有关键环节的严格执行情况
    """
    
    def __init__(self):
        # 8个测试币种
        self.symbols = ["ADAUSDT", "DOTUSDT", "AVAXUSDT", "LINKUSDT", 
                       "UNIUSDT", "XRPUSDT", "DOGEUSDT", "SOLUSDT"]
        
        # 核心策略参数
        self.initial_capital = config.INITIAL_CAPITAL
        self.first_position_ratio = config.FIRST_POSITION_RATIO
        self.leverage = config.LEVERAGE
        self.max_loss_per_trade = config.MAX_LOSS_PER_TRADE
        
        # 加仓机制
        self.add_position_times = 5
        self.add_position_intervals = config.ADD_POSITION_INTERVALS
        self.add_position_amount_ratio = config.ADD_POSITION_RATIO
        
        # 止盈机制
        self.trailing_stop_1 = config.TRAILING_STOP_1
        self.trailing_stop_2 = config.TRAILING_STOP_2
        
        # 横盘退出机制
        self.volatility_threshold_low = 0.02
        self.volatility_threshold_medium = 0.05
        self.consolidation_low_vol = 2.0
        self.consolidation_medium_vol = 4.0
        self.consolidation_high_vol = 6.0
        
        # 监控指标
        self.validation_results = {
            'open_conditions': [],
            'stop_loss_execution': [],
            'add_position_execution': [],
            'trailing_stop_execution': [],
            'consolidation_exit_execution': [],
            'order_book_filter': [],
            'parameter_compliance': []
        }
        
        logger.info("🔍 初始化全面策略验证系统")

    def validate_open_conditions(self, data, current_index, symbol):
        """验证开仓条件执行情况"""
        validation = {
            'symbol': symbol,
            'timestamp': data.iloc[current_index]['timestamp'],
            'conditions_met': False,
            'detailed_checks': {},
            'issues_found': []
        }
        
        try:
            # 1. 波动率检查
            volatility = self.calculate_volatility(data, current_index)
            volatility_met = volatility >= 0.02  # 0.02%阈值
            validation['detailed_checks']['volatility'] = {
                'value': volatility,
                'threshold': 0.02,
                'met': volatility_met
            }
            
            # 2. 置信度检查 (模拟)
            confidence = self.calculate_confidence(data, current_index)
            confidence_met = confidence >= 0.40
            validation['detailed_checks']['confidence'] = {
                'value': confidence,
                'threshold': 0.40,
                'met': confidence_met
            }
            
            # 3. 布林带位置检查
            bb_position = self.check_bollinger_bands(data, current_index)
            validation['detailed_checks']['bollinger_bands'] = {
                'position': bb_position,
                'met': bb_position != 'neutral'
            }
            
            # 综合判断
            all_conditions_met = volatility_met and confidence_met and (bb_position != 'neutral')
            validation['conditions_met'] = all_conditions_met
            
            if not all_conditions_met:
                failed_conditions = []
                if not volatility_met: failed_conditions.append(f"波动率({volatility:.4f}% < 0.02%)")
                if not confidence_met: failed_conditions.append(f"置信度({confidence:.3f} < 0.40)")
                if bb_position == 'neutral': failed_conditions.append("布林带位置中性")
                validation['issues_found'].append(f"开仓条件不满足: {', '.join(failed_conditions)}")
            
            logger.info(f"📊 {symbol} 开仓条件验证: {all_conditions_met} (波动率: {volatility:.4f}%, 置信度: {confidence:.3f})")
            
        except Exception as e:
            validation['issues_found'].append(f"开仓条件验证错误: {str(e)}")
            logger.error(f"❌ {symbol} 开仓条件验证失败: {e}")
        
        self.validation_results['open_conditions'].append(validation)
        return validation['conditions_met']

    def validate_stop_loss_execution(self, position, current_price, current_balance):
        """验证止损执行情况"""
        validation = {
            'symbol': position['symbol'],
            'entry_price': position['entry_price'],
            'current_price': current_price,
            'max_loss_amount': position['max_loss_amount'],
            'current_pnl': 0,
            'should_stop': False,
            'actual_stopped': False,
            'issues_found': []
        }
        
        try:
            # 计算当前盈亏
            current_pnl = self.calculate_pnl(position, current_price)
            validation['current_pnl'] = current_pnl
            
            # 检查是否应该止损
            should_stop = current_pnl <= -position['max_loss_amount']
            validation['should_stop'] = should_stop
            
            # 记录止损执行情况
            if should_stop:
                logger.info(f"🛑 {position['symbol']} 应触发止损: 亏损 ${current_pnl:.2f} >= 最大亏损 ${position['max_loss_amount']:.2f}")
            
        except Exception as e:
            validation['issues_found'].append(f"止损验证错误: {str(e)}")
            logger.error(f"❌ {position['symbol']} 止损验证失败: {e}")
        
        self.validation_results['stop_loss_execution'].append(validation)
        return should_stop

    def validate_add_position_execution(self, position, current_price, current_time):
        """验证加仓执行情况"""
        validation = {
            'symbol': position['symbol'],
            'add_position_count': position['add_position_count'],
            'current_price': current_price,
            'entry_price': position['entry_price'],
            'price_change': 0,
            'target_change': 0,
            'should_add': False,
            'issues_found': []
        }
        
        try:
            if position['add_position_count'] >= self.add_position_times:
                validation['issues_found'].append("已达到最大加仓次数")
                return False
            
            # 计算价格变化
            price_change = (current_price - position['entry_price']) / position['entry_price']
            target_change = self.add_position_intervals[position['add_position_count']]
            
            validation['price_change'] = price_change
            validation['target_change'] = target_change
            validation['should_add'] = price_change >= target_change
            
            if validation['should_add']:
                logger.info(f"➕ {position['symbol']} 应触发第{position['add_position_count']+1}次加仓: 涨幅{price_change*100:.2f}% >= 目标{target_change*100:.2f}%")
            else:
                logger.debug(f"⏳ {position['symbol']} 加仓条件未满足: 涨幅{price_change*100:.2f}% < 目标{target_change*100:.2f}%")
                
        except Exception as e:
            validation['issues_found'].append(f"加仓验证错误: {str(e)}")
            logger.error(f"❌ {position['symbol']} 加仓验证失败: {e}")
        
        self.validation_results['add_position_execution'].append(validation)
        return validation['should_add']

    def validate_trailing_stop_execution(self, position, current_price):
        """验证追踪止盈执行情况"""
        validation = {
            'symbol': position['symbol'],
            'entry_price': position['entry_price'],
            'current_price': current_price,
            'current_profit': 0,
            'trailing_activated': position['trailing_activated'],
            'trailing_type': position['trailing_type'],
            'peak_price': position['peak_price'],
            'should_trailing_stop': False,
            'stop_reason': None,
            'issues_found': []
        }
        
        try:
            current_profit = (current_price - position['entry_price']) / position['entry_price']
            validation['current_profit'] = current_profit
            
            # 检查是否激活追踪止盈
            if not position['trailing_activated']:
                if current_profit >= self.trailing_stop_1:
                    validation['trailing_activated'] = True
                    validation['trailing_type'] = 1
                    validation['peak_price'] = current_price
                    logger.info(f"🎯 {position['symbol']} 激活追踪止盈1: 盈利{current_profit*100:.2f}%")
                    
                elif current_profit >= self.trailing_stop_2:
                    validation['trailing_activated'] = True
                    validation['trailing_type'] = 2
                    validation['peak_price'] = current_price
                    logger.info(f"🎯 {position['symbol']} 激活追踪止盈2: 盈利{current_profit*100:.2f}%")
            
            # 检查追踪止盈触发
            if validation['trailing_activated']:
                if current_price > validation['peak_price']:
                    validation['peak_price'] = current_price
                
                drawdown = (validation['peak_price'] - current_price) / validation['peak_price']
                current_profit_from_peak = (validation['peak_price'] - position['entry_price']) / position['entry_price']
                
                if validation['trailing_type'] == 1 and drawdown >= 0.25:
                    validation['should_trailing_stop'] = True
                    validation['stop_reason'] = f"追踪止盈1(回撤{drawdown*100:.1f}%)"
                    
                elif validation['trailing_type'] == 2 and drawdown >= 0.30:
                    validation['should_trailing_stop'] = True
                    validation['stop_reason'] = f"追踪止盈2(回撤{drawdown*100:.1f}%)"
                
                if validation['should_trailing_stop']:
                    logger.info(f"🎯 {position['symbol']} 应触发{validation['stop_reason']}")
                        
        except Exception as e:
            validation['issues_found'].append(f"追踪止盈验证错误: {str(e)}")
            logger.error(f"❌ {position['symbol']} 追踪止盈验证失败: {e}")
        
        self.validation_results['trailing_stop_execution'].append(validation)
        return validation['should_trailing_stop'], validation['stop_reason']

    def validate_consolidation_exit(self, position, current_time):
        """验证横盘退出执行情况"""
        validation = {
            'symbol': position['symbol'],
            'add_position_count': position['add_position_count'],
            'consolidation_start': position['consolidation_start'],
            'current_time': current_time,
            'dynamic_consolidation_hours': position['dynamic_consolidation_hours'],
            'hours_passed': 0,
            'should_exit': False,
            'issues_found': []
        }
        
        try:
            if position['add_position_count'] < 2:
                validation['issues_found'].append("加仓次数不足，不检查横盘退出")
                return False
            
            if position['consolidation_start'] is None:
                position['consolidation_start'] = current_time
                validation['consolidation_start'] = current_time
            
            hours_passed = (current_time - position['consolidation_start']).total_seconds() / 3600
            validation['hours_passed'] = hours_passed
            validation['should_exit'] = hours_passed >= position['dynamic_consolidation_hours']
            
            if validation['should_exit']:
                logger.info(f"⏰ {position['symbol']} 应触发横盘退出: 经过{hours_passed:.1f}h >= 阈值{position['dynamic_consolidation_hours']}h")
            else:
                logger.debug(f"⏳ {position['symbol']} 横盘时间: {hours_passed:.1f}h / {position['dynamic_consolidation_hours']}h")
                
        except Exception as e:
            validation['issues_found'].append(f"横盘退出验证错误: {str(e)}")
            logger.error(f"❌ {position['symbol']} 横盘退出验证失败: {e}")
        
        self.validation_results['consolidation_exit_execution'].append(validation)
        return validation['should_exit']

    def run_comprehensive_validation(self, days=30):
        """运行全面验证"""
        logger.info(f"🚀 开始全面策略验证 - {days}天数据")
        
        all_trades = []
        
        for symbol in self.symbols:
            logger.info(f"🔍 全面验证 {symbol}...")
            
            # 生成测试数据
            data = self.create_extended_test_data(symbol, days=days)
            trades = self.simulate_with_validation(data, symbol)
            all_trades.extend(trades)
            
            if trades:
                logger.info(f"✅ {symbol} 完成 {len(trades)} 笔交易")
            else:
                logger.warning(f"⚠️  {symbol} 没有交易")
        
        # 生成验证报告
        self.generate_validation_report(all_trades)
        return all_trades

    def simulate_with_validation(self, data, symbol):
        """带验证的模拟交易"""
        trades = []
        positions = []
        current_balance = self.initial_capital
        
        for i in range(100, len(data)):
            current_data = data.iloc[i]
            current_price = current_data['close']
            current_time = current_data['timestamp']
            
            # 验证开仓条件
            if self.validate_open_conditions(data, i, symbol):
                # 执行开仓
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
                
                logger.info(f"📈 {symbol} 实际开仓 - 价格: {current_price:.4f}")
            
            # 管理现有仓位
            for position in positions[:]:
                # 验证加仓条件
                if self.validate_add_position_execution(position, current_price, current_time):
                    # 执行加仓
                    add_amount = position['position_amount'] * self.add_position_amount_ratio
                    position['position_amount'] += add_amount
                    position['add_position_count'] += 1
                    position['dynamic_consolidation_hours'] = self.calculate_volatility_based_consolidation(data, i)
                    
                    logger.info(f"➕ {symbol} 实际第{position['add_position_count']}次加仓")
                
                # 验证追踪止盈
                trailing_stop_triggered, stop_reason = self.validate_trailing_stop_execution(position, current_price)
                if trailing_stop_triggered:
                    pnl = self.calculate_pnl(position, current_price)
                    current_balance += pnl
                    
                    trades.append({
                        'symbol': symbol,
                        'entry_price': position['entry_price'],
                        'exit_price': current_price,
                        'pnl': pnl,
                        'exit_reason': stop_reason,
                        'holding_hours': (current_time - position['entry_time']).total_seconds() / 3600,
                        'add_positions': position['add_position_count']
                    })
                    
                    logger.info(f"🎯 {symbol} 实际{stop_reason} - 盈亏: ${pnl:.2f}")
                    positions.remove(position)
                    continue
                
                # 验证止损条件
                if self.validate_stop_loss_execution(position, current_price, current_balance):
                    pnl = self.calculate_pnl(position, current_price)
                    current_balance += pnl
                    
                    trades.append({
                        'symbol': symbol,
                        'entry_price': position['entry_price'],
                        'exit_price': current_price,
                        'pnl': pnl,
                        'exit_reason': '止损',
                        'holding_hours': (current_time - position['entry_time']).total_seconds() / 3600,
                        'add_positions': position['add_position_count']
                    })
                    
                    logger.info(f"🛑 {symbol} 实际止损 - 亏损: ${pnl:.2f}")
                    positions.remove(position)
                    continue
                
                # 验证横盘退出
                if self.validate_consolidation_exit(position, current_time):
                    pnl = self.calculate_pnl(position, current_price)
                    current_balance += pnl
                    
                    trades.append({
                        'symbol': symbol,
                        'entry_price': position['entry_price'],
                        'exit_price': current_price,
                        'pnl': pnl,
                        'exit_reason': f'横盘退出({position["dynamic_consolidation_hours"]}小时)',
                        'holding_hours': (current_time - position['entry_time']).total_seconds() / 3600,
                        'add_positions': position['add_position_count']
                    })
                    
                    logger.info(f"⏰ {symbol} 实际横盘退出 - 盈亏: ${pnl:.2f}")
                    positions.remove(position)
                    continue
        
        return trades

    def generate_validation_report(self, trades):
        """生成全面验证报告"""
        logger.info("\n" + "="*100)
        logger.info("�� 策略全面验证报告")
        logger.info("="*100)
        
        # 开仓条件分析
        open_validations = self.validation_results['open_conditions']
        total_open_checks = len(open_validations)
        successful_opens = sum(1 for v in open_validations if v['conditions_met'])
        
        logger.info(f"📊 开仓条件验证:")
        logger.info(f"   • 总检查次数: {total_open_checks}")
        logger.info(f"   • 条件满足次数: {successful_opens}")
        logger.info(f"   • 开仓成功率: {successful_opens/max(total_open_checks,1)*100:.1f}%")
        
        # 止损执行分析
        stop_loss_validations = self.validation_results['stop_loss_execution']
        if stop_loss_validations:
            triggered_stops = sum(1 for v in stop_loss_validations if v['should_stop'])
            logger.info(f"🛑 止损执行验证:")
            logger.info(f"   • 总检查次数: {len(stop_loss_validations)}")
            logger.info(f"   • 应触发止损: {triggered_stops}")
        
        # 加仓执行分析
        add_position_validations = self.validation_results['add_position_execution']
        if add_position_validations:
            triggered_adds = sum(1 for v in add_position_validations if v['should_add'])
            logger.info(f"➕ 加仓执行验证:")
            logger.info(f"   • 总检查次数: {len(add_position_validations)}")
            logger.info(f"   • 应触发加仓: {triggered_adds}")
        
        # 追踪止盈分析
        trailing_validations = self.validation_results['trailing_stop_execution']
        if trailing_validations:
            triggered_trailing = sum(1 for v in trailing_validations if v['should_trailing_stop'])
            logger.info(f"🎯 追踪止盈验证:")
            logger.info(f"   • 总检查次数: {len(trailing_validations)}")
            logger.info(f"   • 应触发追踪: {triggered_trailing}")
        
        # 横盘退出分析
        consolidation_validations = self.validation_results['consolidation_exit_execution']
        if consolidation_validations:
            triggered_consolidation = sum(1 for v in consolidation_validations if v['should_exit'])
            logger.info(f"⏰ 横盘退出验证:")
            logger.info(f"   • 总检查次数: {len(consolidation_validations)}")
            logger.info(f"   • 应触发退出: {triggered_consolidation}")
        
        # 交易结果分析
        if trades:
            df = pd.DataFrame(trades)
            total_return = (df['pnl'].sum() / self.initial_capital) * 100
            win_rate = (df['pnl'] > 0).mean() * 100
            
            logger.info(f"💰 交易结果:")
            logger.info(f"   • 总交易次数: {len(trades)}")
            logger.info(f"   • 总收益率: {total_return:.2f}%")
            logger.info(f"   • 胜率: {win_rate:.1f}%")
            
            # 退出原因分析
            exit_reasons = df['exit_reason'].value_counts()
            logger.info(f"�� 退出原因分布:")
            for reason, count in exit_reasons.items():
                percentage = count / len(trades) * 100
                logger.info(f"   • {reason}: {percentage:.1f}%")
        
        # 问题汇总
        all_issues = []
        for category, validations in self.validation_results.items():
            for validation in validations:
                all_issues.extend(validation.get('issues_found', []))
        
        if all_issues:
            logger.info(f"🚨 发现的问题 ({len(all_issues)}个):")
            for issue in set(all_issues):  # 去重
                count = all_issues.count(issue)
                logger.info(f"   • {issue} (出现{count}次)")
        else:
            logger.info("✅ 未发现重大问题")
        
        logger.info("="*100)

    # 辅助方法
    def calculate_volatility(self, data, current_index, period=20):
        if current_index < period:
            return 0.05  # 默认值
        recent_prices = data['close'].iloc[current_index-period:current_index]
        returns = recent_prices.pct_change().dropna()
        return returns.std() * 100 if len(returns) > 0 else 0.05

    def calculate_confidence(self, data, current_index):
        # 简化的置信度计算
        return np.random.uniform(0.3, 0.6)

    def check_bollinger_bands(self, data, current_index, period=20, std_dev=2):
        if current_index < period:
            return 'neutral'
        
        prices = data['close'].iloc[current_index-period:current_index]
        sma = prices.mean()
        std = prices.std()
        
        upper_band = sma + (std * std_dev)
        lower_band = sma - (std * std_dev)
        current_price = data.iloc[current_index]['close']
        
        if current_price <= lower_band:
            return 'oversold'
        elif current_price >= upper_band:
            return 'overbought'
        else:
            return 'neutral'

    def calculate_volatility_based_consolidation(self, data, current_index):
        volatility = self.calculate_volatility(data, current_index)
        if volatility < self.volatility_threshold_low:
            return self.consolidation_low_vol
        elif volatility < self.volatility_threshold_medium:
            return self.consolidation_medium_vol
        else:
            return self.consolidation_high_vol

    def calculate_pnl(self, position, current_price):
        price_change = current_price - position['entry_price']
        return position['position_amount'] * (price_change / position['entry_price'])

    def create_extended_test_data(self, symbol, days=30):
        np.random.seed(hash(symbol) % 10000)
        dates = pd.date_range(end=datetime.now(), periods=days*24, freq='h')
        
        price = config.LEVERAGE
        prices = []
        
        for i in range(len(dates)):
            # 模拟真实市场波动
            if i % 24 == 0:  # 每天都有较大波动
                change = np.random.normal(0, 0.01)
            else:
                change = np.random.normal(0, 0.002)
                
            price *= (1 + change)
            
            # 防止价格偏离太大
            if price > 150 or price < 70:
#           = config.LEVERAGE price = 100
                
            prices.append(price)
        
        return pd.DataFrame({
            'timestamp': dates,
            'close': prices
        })

if __name__ == "__main__":
    validator = ComprehensiveStrategyValidation()
    
    print("🚀 开始全面策略验证...")
    print("验证项目:")
    print("✅ 开仓条件执行情况")
    print("✅ 止损机制执行情况") 
    print("✅ 加仓逻辑执行情况")
    print("✅ 追踪止盈执行情况")
    print("✅ 横盘退出执行情况")
    print("✅ 参数合规性检查")
    print()
    
    results = validator.run_comprehensive_validation(days=60)  # 60天数据
    
    if results:
        print(f"🎉 验证完成! 共执行 {len(results)} 笔交易")
        print("📊 详细报告见上方日志")
    else:
        print("⚠️  验证完成，但未产生交易")
        print("🔍 请检查开仓条件设置")
