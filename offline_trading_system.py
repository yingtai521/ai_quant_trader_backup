
"""
离线交易系统 - 不依赖网络连接
"""

import numpy as np
import pandas as pd
from fixed_data_loader import FixedDataLoader

class OfflineTradingSystem:
    def __init__(self):
        self.data_loader = FixedDataLoader()
        self.optimizer = FixedOptimizer()
    
    def run_complete_analysis(self):
        """运行完整分析"""
        print("🚀 启动离线交易分析")
        print("=" * 50)
        
        # 1. 加载数据
        print("1. 📊 加载数据...")
        prices = self.data_loader.load_all_data()
        print(f"   ✅ 加载 {len(prices)} 个价格点")
        
        # 2. 参数优化
        print("2. 🎯 参数优化...")
        best_params = self.optimizer.optimize_parameters()
        
        if best_params:
            print(f"   ✅ 找到最佳参数: {best_params}")
            
            # 3. 使用最佳参数运行最终回测
            print("3. 📈 最终回测...")
            final_result = self.optimizer.run_backtest(
                prices, 
                best_params['lookback_period'], 
                best_params['signal_threshold']
            )
            
            if final_result:
                print(f"   ✅ 最终结果:")
                print(f"      收益率: {final_result['total_return']:.2f}%")
                print(f"      交易次数: {final_result['total_trades']}")
                print(f"      胜率: {final_result['win_rate']:.1f}%")
                print(f"      最终资金: ${final_result['final_balance']:,.2f}")
                
                return {
                    'best_params': best_params,
                    'final_result': final_result,
                    'data_points': len(prices)
                }
        
        return None
    
    def generate_trading_report(self, analysis_result):
        """生成交易报告"""
        if not analysis_result:
            return
        
        print("
📋 交易分析报告")
        print("=" * 60)
        print(f"📊 数据规模: {analysis_result['data_points']} 个价格点")
        print(f"🎯 最佳参数:")
        print(f"   - Lookback Period: {analysis_result['best_params']['lookback_period']}")
        print(f"   - Signal Threshold: {analysis_result['best_params']['signal_threshold']:.2f}")
        
        result = analysis_result['final_result']
        print(f"📈 回测绩效:")
        print(f"   - 总收益率: {result['total_return']:.2f}%")
        print(f"   - 交易次数: {result['total_trades']}次")
        print(f"   - 胜率: {result['win_rate']:.1f}%")
        print(f"   - 最终资金: ${result['final_balance']:,.2f}")
        
        # 风险评估
        if result['total_return'] > 0:
            risk_level = "低风险" if result['win_rate'] > 60 else "中等风险"
        else:
            risk_level = "高风险"
        
        print(f"⚖️  风险评估: {risk_level}")
        
        # 建议
        if result['total_return'] > 20 and result['win_rate'] > 55:
            recommendation = "✅ 策略表现优秀，建议进行模拟交易"
        elif result['total_return'] > 0:
            recommendation = "⚠️  策略有盈利潜力，需要进一步优化"
        else:
            recommendation = "❌ 策略需要重大调整"
        
        print(f"💡 建议: {recommendation}")

if __name__ == "__main__":
    # 测试网络连接
    test_network_connection()
    
    print("\n" + "="*50)
    print("🚀 启动离线交易分析系统")
    print("="*50)
    
    system = OfflineTradingSystem()
    result = system.run_complete_analysis()
    
    if result:
        system.generate_trading_report(result)
        print("\n🎉 离线分析完成!")
    else:
        print("\n❌ 分析失败")
