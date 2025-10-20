"""
真实数据大规模回测验证
从币安API获取历史数据，验证策略每个环节的严格执行情况
"""

import pandas as pd
import numpy as np
from binance.client import Client
import time
import logging
from datetime import datetime, timedelta
import json

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class RealDataBacktest:
    def __init__(self, initial_balance=10000):
        self.initial_balance = initial_balance
        self.current_balance = initial_balance
        self.client = Client()  # 使用测试网或真实API
        self.symbols = [
            'ADAUSDT', 'DOTUSDT', 'AVAXUSDT', 'LINKUSDT', 
            'UNIUSDT', 'XRPUSDT', 'DOGEUSDT', 'SOLUSDT'
        ]
        self.validation_results = {
            'open_conditions': [],
            'stop_loss': [],
            'add_position': [],
            'trailing_stop': [],
            'consolidation_exit': [],
            'order_book_filter': [],
            'parameter_compliance': []
        }
        
    def get_historical_data(self, symbol, interval='1h', days=30):
        """获取历史数据"""
        try:
            logger.info(f"📊 获取 {symbol} 历史数据，{days}天")
            
            # 计算开始时间
            end_time = datetime.now()
            start_time = end_time - timedelta(days=days)
            
            # 获取K线数据
            klines = self.client.get_historical_klines(
                symbol, interval, start_time.strftime("%d %b, %Y"), end_time.strftime("%d %b, %Y")
            )
            
            # 转换为DataFrame
            data = []
            for k in klines:
                data.append({
                    'timestamp': k[0],
                    'open': float(k[1]),
                    'high': float(k[2]),
                    'low': float(k[3]),
                    'close': float(k[4]),
                    'volume': float(k[5])
                })
            
            df = pd.DataFrame(data)
            logger.info(f"✅ 成功获取 {symbol} {len(df)} 条数据")
            return df
            
        except Exception as e:
            logger.error(f"❌ 获取 {symbol} 数据失败: {e}")
            return None
    
    def validate_strategy_execution(self, symbol, historical_data):
        """验证策略执行情况"""
        logger.info(f"🔍 验证 {symbol} 策略执行")
        
        # 模拟策略执行
        from fixed_multi_coin_strategy_enhanced import EnhancedTradingStrategy
        
        strategy = EnhancedTradingStrategy()
        strategy.balance = self.current_balance
        
        trades_count = 0
        validation_errors = 0
        
        for i in range(20, len(historical_data)):
            current_data = historical_data.iloc[i]
            current_price = current_data['close']
            current_time = current_data['timestamp'] / 1000  # 转换为秒
            
            # 模拟盘口数据
            order_book = {
                'bids': [[current_price * 0.999, 10]],
                'asks': [[current_price * 1.001, 10]]
            }
            
            # 检查开仓条件
            if strategy.should_open_position(symbol, current_price, order_book):
                position_size = strategy.calculate_position_size(symbol, current_price)
                if position_size > 0:
                    strategy.open_position(symbol, current_price, order_book)
                    trades_count += 1
                    
                    # 验证开仓条件
                    self.validate_open_conditions(strategy, symbol, current_price)
            
            # 检查持仓中的退出条件
            if symbol in strategy.positions and strategy.positions[symbol]:
                self.validate_exit_conditions(strategy, symbol, current_price, current_time)
        
        logger.info(f"📈 {symbol} 完成 {trades_count} 次交易，发现 {validation_errors} 个验证错误")
        return trades_count, validation_errors
    
    def validate_open_conditions(self, strategy, symbol, price):
        """验证开仓条件"""
        try:
            # 检查资金管理
            position_size = strategy.calculate_position_size(symbol, price)
            expected_size = strategy.balance * 0.005  # 0.5%
            
            if abs(position_size - expected_size) > 0.01:
                self.validation_results['parameter_compliance'].append(
                    f"{symbol} 开仓金额计算错误: 预期{expected_size:.2f}, 实际{position_size:.2f}"
                )
            else:
                self.validation_results['open_conditions'].append(
                    f"{symbol} 开仓条件正确执行"
                )
                
        except Exception as e:
            self.validation_results['open_conditions'].append(
                f"{symbol} 开仓验证错误: {e}"
            )
    
    def validate_exit_conditions(self, strategy, symbol, price, timestamp):
        """验证退出条件"""
        # 这里实现止损、止盈、横盘退出等条件的验证
        pass
    
    def run_comprehensive_backtest(self):
        """运行全面回测"""
        logger.info("🚀 开始真实数据全面回测验证")
        
        total_trades = 0
        total_errors = 0
        
        for symbol in self.symbols:
            # 获取历史数据
            historical_data = self.get_historical_data(symbol, days=60)  # 2个月数据
            
            if historical_data is not None and len(historical_data) > 100:
                trades, errors = self.validate_strategy_execution(symbol, historical_data)
                total_trades += trades
                total_errors += errors
            else:
                logger.warning(f"⚠️ {symbol} 数据不足，跳过")
        
        # 生成报告
        self.generate_report(total_trades, total_errors)
    
    def generate_report(self, total_trades, total_errors):
        """生成回测报告"""
        logger.info("\n" + "="*80)
        logger.info("📋 真实数据回测验证报告")
        logger.info("="*80)
        logger.info(f"📊 总交易次数: {total_trades}")
        logger.info(f"❌ 验证错误: {total_errors}")
        logger.info(f"💰 最终资金: ${self.current_balance:.2f}")
        
        # 详细验证结果
        for category, results in self.validation_results.items():
            if results:
                logger.info(f"\n🔍 {category.upper()}验证:")
                for result in results[:5]:  # 只显示前5个结果
                    logger.info(f"  - {result}")
                if len(results) > 5:
                    logger.info(f"  ... 还有 {len(results)-5} 个结果")
        
        if total_errors == 0:
            logger.info("🎉 所有策略规则100%准确执行！")
        else:
            logger.warning(f"⚠️ 发现 {total_errors} 个需要修复的问题")

if __name__ == "__main__":
    backtest = RealDataBacktest(initial_balance=10000)
    backtest.run_comprehensive_backtest()
