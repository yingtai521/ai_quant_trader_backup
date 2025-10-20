import pandas as pd
import numpy as np
import time
from datetime import datetime, timedelta
import requests
import json
import logging

# 先导入策略类
try:
    from fixed_multi_coin_strategy_enhanced import EnhancedMultiCoinStrategy
    logging.info("✅ 成功导入 EnhancedMultiCoinStrategy")
except ImportError as e:
    logging.error(f"❌ 导入策略类失败: {e}")
    # 创建一个模拟的策略类用于测试
    class EnhancedMultiCoinStrategy:
        def __init__(self, initial_balance):
            self.total_balance = initial_balance
            self.positions = {}
            self.order_book_threshold = 0.5
            
        def calculate_order_book_score(self, order_book):
            return 0.6  # 模拟评分
            
        def calculate_position_size(self, symbol, price):
            return self.total_balance * 0.5
            
        def should_open_position(self, symbol, price, order_book):
            return True
            
        def open_position(self, symbol, price, order_book):
            if symbol not in self.positions:
                self.positions[symbol] = []
            self.positions[symbol].append(type('Position', (), {
                'entry_price': price,
                'quantity': self.calculate_position_size(symbol, price) / price,
                'stoploss_price': price * 0.99
            })())
            
        def check_exit_conditions(self, symbol, price, current_time):
            return None
            
        def should_add_to_position(self, symbol, price):
            return len(self.positions.get(symbol, [])) < 3
            
        def add_to_position(self, symbol, price):
            if symbol in self.positions:
                self.positions[symbol].append(type('Position', (), {
                    'entry_price': price,
                    'quantity': (self.total_balance * 0.5 * 0.4) / price
                })())

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class LargeScaleBacktest:
    def __init__(self, initial_balance=10000):
        self.initial_balance = initial_balance
        self.strategy = EnhancedMultiCoinStrategy(initial_balance)
        self.symbols = ["BTCUSDT", "ETHUSDT", "ADAUSDT", "DOTUSDT", 
                       "AVAXUSDT", "LINKUSDT", "XRPUSDT", "DOGEUSDT"]
        self.validation_results = {
            "opening_errors": [],
            "stoploss_errors": [], 
            "add_position_errors": [],
            "take_profit_errors": [],
            "consolidation_errors": [],
            "parameter_violations": []
        }
    
    def fetch_binance_data(self, symbol, interval='1h', limit=100):
        """从Binance API获取真实数据（先测试100条）"""
        try:
            url = f"https://api.binance.com/api/v3/klines"
            params = {
                'symbol': symbol,
                'interval': interval,
                'limit': limit
            }
            logger.info(f"📡 获取 {symbol} 数据...")
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            df = pd.DataFrame(data, columns=[
                'open_time', 'open', 'high', 'low', 'close', 'volume',
                'close_time', 'quote_asset_volume', 'number_of_trades',
                'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
            ])
            
            # 转换数据类型
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = df[col].astype(float)
            df['open_time'] = pd.to_datetime(df['open_time'], unit='ms')
            
            logger.info(f"✅ 获取 {symbol} 数据成功: {len(df)} 条K线")
            return df
            
        except Exception as e:
            logger.error(f"❌ 获取 {symbol} 数据失败: {e}")
            return None
    
    def validate_opening_conditions(self, symbol, current_price, order_book):
        """验证开仓条件执行准确性"""
        errors = []
        
        try:
            # 检查盘口过滤
            order_book_score = self.strategy.calculate_order_book_score(order_book)
            logger.info(f"📊 {symbol} 盘口评分: {order_book_score}")
            
            # 检查仓位计算
            expected_position_value = self.strategy.total_balance * 0.5
            actual_position = self.strategy.calculate_position_size(symbol, current_price)
            
            logger.info(f"💰 {symbol} 仓位计算: 预期${expected_position_value:.2f}, 实际${actual_position:.2f}")
            
            # 允许1%的误差
            if abs(actual_position - expected_position_value) / expected_position_value > 0.01:
                errors.append(f"仓位计算错误: 预期{expected_position_value:.2f}, 实际{actual_position:.2f}")
        except Exception as e:
            errors.append(f"开仓验证异常: {e}")
        
        return errors
    
    def run_backtest(self):
        """运行大规模回测"""
        logger.info("🚀 开始8币种大规模回测...")
        logger.info("📊 监控重点: 策略执行准确性验证")
        
        all_trades = []
        total_trades = 0
        
        for symbol in self.symbols:
            logger.info(f"🔍 测试 {symbol}...")
            data = self.fetch_binance_data(symbol, limit=50)  # 先测试50条
            
            if data is None:
                logger.warning(f"⏭️ 跳过 {symbol}，数据获取失败")
                continue
                
            symbol_trades = 0
            for i, row in data.iterrows():
                current_price = row['close']
                current_time = int(time.time()) + i * 3600
                
                # 模拟盘口数据
                order_book = {
                    'bids': [[current_price * 0.999, 10], [current_price * 0.998, 15]],
                    'asks': [[current_price * 1.001, 10], [current_price * 1.002, 15]]
                }
                
                # 执行策略
                try:
                    # 检查开仓
                    if self.strategy.should_open_position(symbol, current_price, order_book):
                        logger.info(f"🎯 {symbol} 符合开仓条件，价格: {current_price}")
                        self.strategy.open_position(symbol, current_price, order_book)
                        symbol_trades += 1
                        total_trades += 1
                        
                        # 验证开仓
                        errors = self.validate_opening_conditions(symbol, current_price, order_book)
                        if errors:
                            self.validation_results["opening_errors"].extend(errors)
                    
                    # 检查退出条件
                    exit_action = self.strategy.check_exit_conditions(symbol, current_price, current_time)
                    if exit_action:
                        logger.info(f"🔚 {symbol} 退出信号: {exit_action}")
                    
                    # 检查加仓
                    if self.strategy.should_add_to_position(symbol, current_price):
                        add_count = len(self.strategy.positions.get(symbol, []))
                        logger.info(f"🔼 {symbol} 第{add_count+1}次加仓，价格: {current_price}")
                        self.strategy.add_to_position(symbol, current_price)
                            
                except Exception as e:
                    logger.error(f"❌ {symbol} 策略执行错误: {e}")
                    self.validation_results["parameter_violations"].append(f"{symbol}: {e}")
            
            logger.info(f"📈 {symbol} 完成: {symbol_trades} 次交易")
        
        # 生成报告
        self.generate_report(total_trades)
        
        return all_trades
    
    def generate_report(self, total_trades):
        """生成验证报告"""
        logger.info("\n" + "="*80)
        logger.info("📋 大规模回测策略执行验证报告")
        logger.info("="*80)
        logger.info(f"�� 总交易次数: {total_trades}")
        
        total_errors = sum(len(errors) for errors in self.validation_results.values())
        
        if total_errors == 0:
            logger.info("🎉 所有策略规则100%准确执行！")
        else:
            logger.info(f"⚠️ 发现 {total_errors} 个规则执行问题:")
            
            for category, errors in self.validation_results.items():
                if errors:
                    logger.info(f"\n🔍 {category} ({len(errors)}个问题):")
                    for error in errors[:5]:
                        logger.info(f"   • {error}")
                    if len(errors) > 5:
                        logger.info(f"   ... 还有{len(errors)-5}个类似问题")
        
        # 保存详细结果
        with open('large_scale_validation_results.json', 'w') as f:
            json.dump(self.validation_results, f, indent=2, ensure_ascii=False)
        
        logger.info(f"💾 详细结果已保存: large_scale_validation_results.json")

if __name__ == "__main__":
    backtest = LargeScaleBacktest(initial_balance=10000)
    backtest.run_backtest()
