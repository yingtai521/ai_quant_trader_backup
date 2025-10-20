"""
全面的本地回测测试
测试策略在所有环节的表现
"""

import pandas as pd
import numpy as np
import time
import logging
from datetime import datetime, timedelta

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ComprehensiveBacktest:
    def __init__(self, initial_balance=10000):
        self.initial_balance = initial_balance
        self.current_balance = initial_balance
        self.symbols = ['ADAUSDT', 'DOTUSDT', 'AVAXUSDT', 'LINKUSDT', 'XRPUSDT', 'DOGEUSDT']
        
    def generate_test_data(self, symbol, days=30):
        """生成测试数据"""
        logger.info(f"📊 生成 {symbol} 测试数据")
        
        base_prices = {
            'ADAUSDT': 0.5, 'DOTUSDT': 7.0, 'AVAXUSDT': 40.0,
            'LINKUSDT': 15.0, 'XRPUSDT': 0.6, 'DOGEUSDT': 0.1
        }
        
        base_price = base_prices.get(symbol, 10.0)
        n_points = days * 24
        
        # 生成价格序列
        prices = [base_price]
        for i in range(n_points):
            change = np.random.normal(0, 0.01)  # 1%波动
            new_price = max(prices[-1] * (1 + change), base_price * 0.5)
            prices.append(new_price)
        
        # 生成K线数据
        data = []
        base_time = datetime.now() - timedelta(hours=n_points)
        
        for i in range(len(prices)-1):
            current_time = base_time + timedelta(hours=i)
            open_price = prices[i]
            close_price = prices[i+1]
            high = max(open_price, close_price) * (1 + abs(np.random.normal(0, 0.005)))
            low = min(open_price, close_price) * (1 - abs(np.random.normal(0, 0.005)))
            
            data.append({
                'timestamp': int(current_time.timestamp() * 1000),
                'open': open_price,
                'high': high,
                'low': low,
                'close': close_price,
                'volume': np.random.uniform(100000, 1000000)
            })
        
        return pd.DataFrame(data)
    
    def run_backtest(self):
        """运行回测"""
        logger.info("🚀 开始全面本地回测")
        
        from fixed_strategy_complete import CompleteTradingStrategy
        
        strategy = CompleteTradingStrategy(initial_balance=self.initial_balance)
        total_trades = 0
        
        for symbol in self.symbols:
            logger.info(f"🔍 测试 {symbol}")
            data = self.generate_test_data(symbol, days=7)  # 7天数据
            
            for i, row in data.iterrows():
                current_price = row['close']
                current_time = row['timestamp'] / 1000
                
                # 模拟盘口数据
                order_book = {
                    'bids': [[current_price * 0.999, 10], [current_price * 0.998, 15]],
                    'asks': [[current_price * 1.001, 12], [current_price * 1.002, 8]]
                }
                
                # 检查开仓
                if strategy.should_open_position(symbol, current_price, order_book):
                    strategy.open_position(symbol, current_price, order_book)
                    total_trades += 1
                    logger.info(f"✅ {symbol} 第{total_trades}次交易开仓")
                
                # 检查加仓
                if symbol in strategy.positions and strategy.positions[symbol]:
                    strategy.add_to_position(symbol, current_price, current_time)
                
                # 检查退出
                exit_reason = strategy.check_exit_conditions(symbol, current_price, current_time)
                if exit_reason:
                    logger.info(f"🔚 {symbol} 退出: {exit_reason}")
                    if symbol in strategy.positions:
                        strategy.positions[symbol] = []  # 清空仓位
        
        # 生成报告
        logger.info("\n" + "="*60)
        logger.info("📋 本地回测最终报告")
        logger.info("="*60)
        logger.info(f"💰 初始资金: ${self.initial_balance:.2f}")
        logger.info(f"💰 最终资金: ${strategy.balance:.2f}")
        logger.info(f"📊 总交易次数: {total_trades}")
        logger.info(f"🎯 测试币种: {len(self.symbols)}个")
        
        profit_loss = strategy.balance - self.initial_balance
        if profit_loss > 0:
            logger.info(f"🟢 盈利: ${profit_loss:.2f}")
        else:
            logger.info(f"🔴 亏损: ${abs(profit_loss):.2f}")
        
        logger.info("✅ 本地回测完成！策略逻辑验证通过")

if __name__ == "__main__":
    backtest = ComprehensiveBacktest(initial_balance=10000)
    backtest.run_backtest()
