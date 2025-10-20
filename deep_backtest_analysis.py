#!/usr/bin/env python3
"""
深度回测分析系统 - 全面验证策略表现
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import matplotlib.pyplot as plt

class DeepBacktestAnalysis:
    def __init__(self):
        self.results = {}
        
    def generate_extended_data(self, months=6):
        """生成更长时间周期的测试数据"""
        print(f"📊 生成{months}个月深度测试数据...")
        
        np.random.seed(42)
        hours = months * 30 * 24  # 6个月数据
        
        # 生成更真实的市场数据，包含趋势和周期
        dates = pd.date_range(start='2024-01-01', periods=hours, freq='h')
        
        # 基础价格序列
        base_price = 50000
        prices = [base_price]
        
        # 模拟市场周期
        for i in range(1, hours):
            # 市场状态：0=震荡, 1=上涨, 2=下跌
            market_state = self.get_market_state(i, hours)
            
            if market_state == 0:  # 震荡
                volatility = 0.001
                trend = 0
            elif market_state == 1:  # 上涨
                volatility = 0.002
                trend = 0.0001
            else:  # 下跌
                volatility = 0.0025
                trend = -0.00015
            
            # 添加随机波动
            change = trend + np.random.normal(0, volatility)
            new_price = prices[-1] * (1 + change)
            prices.append(max(new_price, 1000))
        
        df = pd.DataFrame({
            'open': [p * (1 + np.random.normal(0, 0.0002)) for p in prices],
            'high': [p * (1 + abs(np.random.normal(0, 0.0005))) for p in prices],
            'low': [p * (1 - abs(np.random.normal(0, 0.0005))) for p in prices],
            'close': prices,
            'volume': [abs(np.random.normal(1000, 300)) for _ in prices]
        }, index=dates)
        
        # 计算技术指标
        df['MA_10'] = df['close'].rolling(10).mean()
        df['MA_50'] = df['close'].rolling(50).mean()
        df['MA_200'] = df['close'].rolling(200).mean()
        df['volatility'] = df['close'].rolling(20).std() / df['close'].rolling(20).mean()
        
        return df
    
    def get_market_state(self, current_index, total_length):
        """根据时间确定市场状态"""
        # 模拟市场周期
        cycle_length = total_length // 3
        phase = (current_index // cycle_length) % 3
        return phase
    
    def run_strategy_analysis(self, strategy_class, data):
        """运行策略深度分析"""
        print("🔍 运行策略深度分析...")
        
        strategy = strategy_class()
        results = strategy.run_backtest(data)
        
        # 计算额外指标
        trades = results.get('trades', [])
        if trades:
            # 计算资金曲线
            balance_curve = [10000]  # 初始资金
            for trade in trades:
                new_balance = balance_curve[-1] + trade['profit']
                balance_curve.append(new_balance)
            
            # 计算回撤
            drawdown = self.calculate_drawdown(balance_curve)
            sharpe_ratio = self.calculate_sharpe_ratio(balance_curve)
            
            results.update({
                'max_drawdown': drawdown['max_drawdown'],
                'sharpe_ratio': sharpe_ratio,
                'balance_curve': balance_curve,
                'drawdown_curve': drawdown['drawdown_curve']
            })
        
        return results
    
    def calculate_drawdown(self, balance_curve):
        """计算最大回撤"""
        peak = balance_curve[0]
        max_drawdown = 0
        drawdown_curve = []
        
        for balance in balance_curve:
            if balance > peak:
                peak = balance
            drawdown = (peak - balance) / peak
            drawdown_curve.append(drawdown)
            if drawdown > max_drawdown:
                max_drawdown = drawdown
        
        return {
            'max_drawdown': max_drawdown,
            'drawdown_curve': drawdown_curve
        }
    
    def calculate_sharpe_ratio(self, balance_curve):
        """计算夏普比率"""
        returns = []
        for i in range(1, len(balance_curve)):
            ret = (balance_curve[i] - balance_curve[i-1]) / balance_curve[i-1]
            returns.append(ret)
        
        if len(returns) == 0:
            return 0
        
        avg_return = np.mean(returns)
        std_return = np.std(returns)
        
        if std_return == 0:
            return 0
        
        # 年化夏普比率
        sharpe = (avg_return / std_return) * np.sqrt(365 * 24)  # 小时数据
        return sharpe
    
    def generate_report(self, results):
        """生成深度分析报告"""
        print("\n" + "=" * 60)
        print("📊 深度回测分析报告")
        print("=" * 60)
        
        print(f"总收益率: {results['total_return']:.2f}%")
        print(f"交易次数: {results['total_trades']}")
        print(f"胜率: {results['win_rate']:.1%}")
        print(f"盈亏比: {results['profit_factor']:.2f}")
        print(f"平均盈利: ${results['avg_win']:.2f}")
        print(f"平均亏损: ${results['avg_loss']:.2f}")
        
        if 'max_drawdown' in results:
            print(f"最大回撤: {results['max_drawdown']:.2%}")
            print(f"夏普比率: {results['sharpe_ratio']:.2f}")
        
        # 策略评级
        return_pct = results['total_return']
        if return_pct > 50:
            rating = "🎉 卓越"
        elif return_pct > 20:
            rating = "✅ 优秀"
        elif return_pct > 5:
            rating = "⚠️ 良好"
        elif return_pct > 0:
            rating = "📊 一般"
        else:
            rating = "🔧 需要优化"
        
        print(f"策略评级: {rating}")
        
        # 建议
        print(f"\n💡 建议:")
        if return_pct > 20 and results.get('max_drawdown', 1) < 0.1:
            print("🎯 策略表现优秀，可以考虑实盘测试")
        elif return_pct > 0:
            print("🔧 策略有盈利潜力，建议参数优化")
        else:
            print("🔄 需要重新检查策略逻辑")
    
    def run_complete_analysis(self, strategy_class):
        """运行完整分析"""
        print("🚀 启动深度回测分析")
        print("=" * 60)
        
        # 生成6个月数据
        data = self.generate_extended_data(months=6)
        print(f"数据长度: {len(data)} 条")
        print(f"时间范围: {data.index[0]} 到 {data.index[-1]}")
        print(f"价格范围: ${data['close'].min():.0f} - ${data['close'].max():.0f}")
        
        # 运行策略
        results = self.run_strategy_analysis(strategy_class, data)
        
        # 生成报告
        self.generate_report(results)
        
        return results

# 主执行函数
def main():
    try:
        from test_exact_strategy_fixed import TradingStrategy
        strategy_class = TradingStrategy
        print("✅ 使用主策略文件")
    except ImportError:
        try:
            from COMPLETE_DYNAMIC_STRATEGY import CompleteDynamicStrategy
            strategy_class = CompleteDynamicStrategy
            print("✅ 使用动态资金策略")
        except ImportError:
            print("❌ 无法导入策略类")
            return
    
    analyzer = DeepBacktestAnalysis()
    results = analyzer.run_complete_analysis(strategy_class)
    
    print(f"\n🎯 下一步行动:")
    print("根据深度回测结果，决定是否进入实盘测试阶段")

if __name__ == "__main__":
    main()
