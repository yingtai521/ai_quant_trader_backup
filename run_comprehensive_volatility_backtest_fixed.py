import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta
import time
import os

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class VolatilityBacktest:
    def __init__(self):
        self.results = []
        self.symbols = ["ADAUSDT", "DOTUSDT", "AVAXUSDT", "LINKUSDT", "UNIUSDT", "XRPUSDT", "DOGEUSDT", "SOLUSDT"]
        self.timeframes = ["1h", "2h", "4h", "6h", "12h"]
        self.data_periods = {"short": 30, "medium": 90, "long": 180, "extended": 365}
        
    def simulate_market_data(self, symbol, days=180, base_volatility=0.03):
        """模拟市场数据，包含不同波动率环境"""
        np.random.seed(hash(symbol) % 10000)
        
        # 生成基础价格序列 - 修复freq参数
        dates = pd.date_range(end=datetime.now(), periods=days*24, freq='h')  # 改为小写'h'
        price = 100  # 起始价格
        
        prices = []
        volatilities = []
        
        # 模拟不同波动率环境
        for i in range(len(dates)):
            # 周期性变化波动率
            cycle = np.sin(i / (24 * 7) * 2 * np.pi)  # 每周期的波动
            current_vol = base_volatility * (1 + 0.5 * cycle)  # 波动率在50%范围内变化
            
            # 价格变动
            change = np.random.normal(0, current_vol / 100)
            price *= (1 + change)
            
            prices.append(price)
            volatilities.append(current_vol)
        
        return pd.DataFrame({
            'timestamp': dates,
            'close': prices,
            'volatility': volatilities
        })
    
    def calculate_volatility(self, prices, window=20):
        """计算价格波动率"""
        returns = prices.pct_change().dropna()
        if len(returns) < window:
            return returns.std() * 100 if len(returns) > 0 else 0
        return returns.rolling(window=window).std().iloc[-1] * 100
    
    def dynamic_consolidation_time(self, volatility):
        """动态横盘退出时间计算"""
        if volatility < 0.02:
            return 2.0
        elif volatility < 0.05:
            return 4.0
        else:
            return 6.0
    
    def run_strategy_simulation(self, data, symbol, timeframe, period_name):
        """运行策略模拟 - 修复变量名错误"""
        logger.info(f"🔬 测试 {symbol} - {timeframe} - {period_name}")
        
        # 模拟交易
        trades = []
        position = None
        entry_time = None
        entry_price = 0
        
        for i in range(20, len(data)):
            current_data = data.iloc[i]
            current_volatility = self.calculate_volatility(data['close'].iloc[:i+1])
            
            # 模拟交易信号 (随机生成，但基于波动率调整概率)
            volatility_factor = max(0.1, min(1.0, current_volatility / 0.05))
            signal_probability = 0.1 * volatility_factor  # 波动率越高，信号概率越高
            
            # 随机生成交易信号
            if np.random.random() < signal_probability and position is None:
                # 开仓
                position = 'long' if np.random.random() > 0.5 else 'short'
                entry_price = current_data['close']
                entry_time = current_data['timestamp']
                
                # 计算动态横盘退出时间
                consolidation_hours = self.dynamic_consolidation_time(current_volatility)
                
                logger.info(f"📈 {symbol} 开{position}仓 - 价格: {entry_price:.4f}, 波动率: {current_volatility:.4f}%, 横盘退出: {consolidation_hours}小时")
            
            # 如果有持仓，检查退出条件
            if position is not None:
                current_price = current_data['close']
                holding_hours = (current_data['timestamp'] - entry_time).total_seconds() / 3600  # 修复变量名
                
                # 计算动态横盘退出时间
                current_volatility = self.calculate_volatility(data['close'].iloc[:i+1])
                consolidation_hours = self.dynamic_consolidation_time(current_volatility)
                
                # 横盘退出检查
                if holding_hours >= consolidation_hours:
                    # 横盘退出
                    pnl = (current_price - entry_price) if position == 'long' else (entry_price - current_price)
                    pnl_percent = (pnl / entry_price) * 100
                    
                    trades.append({
                        'symbol': symbol,
                        'timeframe': timeframe,
                        'period': period_name,
                        'entry_time': entry_time,
                        'exit_time': current_data['timestamp'],
                        'position': position,
                        'entry_price': entry_price,
                        'exit_price': current_price,
                        'pnl': pnl,
                        'pnl_percent': pnl_percent,
                        'holding_hours': holding_hours,  # 修复变量名
                        'volatility': current_volatility,
                        'consolidation_hours': consolidation_hours,
                        'exit_reason': 'consolidation'
                    })
                    
                    logger.info(f"⏱️  {symbol} 横盘退出 - 持仓: {holding_hours:.1f}小时, 盈亏: {pnl_percent:.2f}%")
                    position = None
                
                # 随机止盈止损 (简化模拟)
                elif np.random.random() < 0.05:  # 5%概率随机退出
                    pnl = (current_price - entry_price) if position == 'long' else (entry_price - current_price)
                    pnl_percent = (pnl / entry_price) * 100
                    
                    trades.append({
                        'symbol': symbol,
                        'timeframe': timeframe,
                        'period': period_name,
                        'entry_time': entry_time,
                        'exit_time': current_data['timestamp'],
                        'position': position,
                        'entry_price': entry_price,
                        'exit_price': current_price,
                        'pnl': pnl,
                        'pnl_percent': pnl_percent,
                        'holding_hours': holding_hours,  # 修复变量名
                        'volatility': current_volatility,
                        'consolidation_hours': consolidation_hours,
                        'exit_reason': 'random_exit'
                    })
                    
                    logger.info(f"🎯 {symbol} 随机退出 - 持仓: {holding_hours:.1f}小时, 盈亏: {pnl_percent:.2f}%")  # 修复变量名
                    position = None
        
        return trades
    
    def analyze_results(self, trades):
        """分析回测结果"""
        if not trades:
            return None
            
        df = pd.DataFrame(trades)
        
        # 基础统计
        total_return = df['pnl_percent'].sum()
        win_rate = (df['pnl_percent'] > 0).mean() * 100
        avg_profit = df[df['pnl_percent'] > 0]['pnl_percent'].mean() if len(df[df['pnl_percent'] > 0]) > 0 else 0
        avg_loss = df[df['pnl_percent'] <= 0]['pnl_percent'].mean() if len(df[df['pnl_percent'] <= 0]) > 0 else 0
        profit_factor = abs(avg_profit / avg_loss) if avg_loss != 0 else float('inf')
        
        # 横盘退出统计
        consolidation_trades = df[df['exit_reason'] == 'consolidation']
        consolidation_ratio = len(consolidation_trades) / len(df) * 100 if len(df) > 0 else 0
        consolidation_avg_holding = consolidation_trades['holding_hours'].mean() if len(consolidation_trades) > 0 else 0
        
        # 波动率适应性分析
        volatility_groups = pd.cut(df['volatility'], bins=[0, 0.02, 0.05, 1.0], labels=['低波动', '中波动', '高波动'])
        df['volatility_group'] = volatility_groups
        vol_performance = df.groupby('volatility_group')['pnl_percent'].mean()
        
        return {
            'total_trades': len(df),
            'total_return_percent': total_return,
            'win_rate': win_rate,
            'avg_profit': avg_profit,
            'avg_loss': avg_loss,
            'profit_factor': profit_factor,
            'consolidation_ratio': consolidation_ratio,
            'consolidation_avg_holding': consolidation_avg_holding,
            'volatility_performance': vol_performance.to_dict(),
            'avg_volatility': df['volatility'].mean()
        }
    
    def run_comprehensive_backtest(self):
        """运行全面回测"""
        logger.info("🚀 开始全面回测验证动态波动率横盘退出机制")
        
        all_trades = []
        
        for symbol in self.symbols:
            for period_name, days in self.data_periods.items():
                # 生成模拟数据
                data = self.simulate_market_data(symbol, days=days)
                
                for timeframe in self.timeframes:
                    # 运行策略模拟
                    trades = self.run_strategy_simulation(data, symbol, timeframe, period_name)
                    all_trades.extend(trades)
        
        # 分析结果
        results = self.analyze_results(all_trades)
        
        if results:
            self.save_detailed_results(all_trades, results)
            self.generate_comprehensive_report(results)
        else:
            logger.error("❌ 没有交易数据生成")
        
        return results
    
    def save_detailed_results(self, trades, summary):
        """保存详细结果"""
        df = pd.DataFrame(trades)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # 保存交易明细
        trades_file = f"volatility_backtest_trades_fixed_{timestamp}.csv"
        df.to_csv(trades_file, index=False)
        logger.info(f"�� 交易明细已保存: {trades_file}")
        
        # 保存汇总结果
        summary_file = f"volatility_backtest_summary_fixed_{timestamp}.csv"
        pd.DataFrame([summary]).to_csv(summary_file, index=False)
        logger.info(f"💾 汇总结果已保存: {summary_file}")
    
    def generate_comprehensive_report(self, results):
        """生成综合报告"""
        logger.info("\n" + "="*80)
        logger.info("🏆 动态波动率横盘退出机制 - 全面回测报告 (修复版)")
        logger.info("="*80)
        
        logger.info(f"📊 总体表现:")
        logger.info(f"   • 总交易次数: {results['total_trades']}")
        logger.info(f"   • 总收益率: {results['total_return_percent']:.2f}%")
        logger.info(f"   • 胜率: {results['win_rate']:.1f}%")
        logger.info(f"   • 盈亏比: {results['profit_factor']:.2f}")
        logger.info(f"   • 平均盈利: {results['avg_profit']:.2f}%")
        logger.info(f"   • 平均亏损: {results['avg_loss']:.2f}%")
        
        logger.info(f"📈 横盘退出机制效果:")
        logger.info(f"   • 横盘退出比例: {results['consolidation_ratio']:.1f}%")
        logger.info(f"   • 平均持仓时间: {results['consolidation_avg_holding']:.1f}小时")
        
        logger.info(f"🌊 波动率适应性表现:")
        for vol_group, performance in results['volatility_performance'].items():
            logger.info(f"   • {vol_group}: {performance:.2f}% 平均收益")
        
        logger.info(f"📋 市场环境分析:")
        logger.info(f"   • 平均波动率: {results['avg_volatility']:.4f}%")
        
        # 性能评估
        if results['profit_factor'] > 2.0 and results['win_rate'] > 40:
            logger.info("✅ 策略表现: 优秀")
        elif results['profit_factor'] > 1.5 and results['win_rate'] > 35:
            logger.info("⚠️  策略表现: 良好")
        else:
            logger.info("❌ 策略表现: 需要优化")
        
        logger.info("="*80)

if __name__ == "__main__":
    backtest = VolatilityBacktest()
    results = backtest.run_comprehensive_backtest()
    
    if results:
        logger.info("🎉 全面回测完成！")
    else:
        logger.error("💥 回测失败")
