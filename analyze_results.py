import pandas as pd
import numpy as np
import os

def analyze_backtest_results():
    print("📊 回测结果深度分析")
    print("=" * 50)
    
    try:
        # 读取回测结果
        if os.path.exists('backtest_results/backtest_results.csv'):
            df = pd.read_csv('backtest_results/backtest_results.csv')
            
            print('💰 回测结果统计:')
            print(f'   总交易次数: {df["total_trades"].sum()}')
            print(f'   平均收益: ${df["profit_loss"].mean():.2f}')
            print(f'   最佳表现: {df["symbol"].iloc[df["profit_loss"].argmax()]} (${df["profit_loss"].max():.2f})')
            print(f'   最差表现: {df["symbol"].iloc[df["profit_loss"].argmin()]} (${df["profit_loss"].min():.2f})')
            print(f'   测试币种数量: {len(df)}')
            
            # 计算更真实的收益（排除异常值）
            realistic_profits = df[df["profit_loss"] < 1000000]  # 过滤异常高收益
            if len(realistic_profits) > 0:
                print(f'   实际平均收益: ${realistic_profits["profit_loss"].mean():.2f}')
        
        # 读取交易日志
        if os.path.exists('backtest_results/detailed_trade_log.csv'):
            trades_df = pd.read_csv('backtest_results/detailed_trade_log.csv')
            
            print('\n🎯 交易详情分析:')
            print(f'   总交易记录: {len(trades_df)}')
            print(f'   平均持仓盈亏: {trades_df["profit_pct"].mean():.2f}%')
            print(f'   胜率: {(trades_df["profit_pct"] > 0).sum() / len(trades_df) * 100:.1f}%')
            
            # 退出原因分析
            exit_reasons = trades_df['exit_reason'].value_counts()
            print('\n🔚 退出原因分布:')
            for reason, count in exit_reasons.items():
                percentage = count / len(trades_df) * 100
                print(f'   {reason}: {count}次 ({percentage:.1f}%)')
        
        # 读取验证结果
        if os.path.exists('backtest_results/validation_results.csv'):
            validation_df = pd.read_csv('backtest_results/validation_results.csv')
            
            print('\n🔍 策略逻辑验证汇总:')
            for _, row in validation_df.iterrows():
                print(f'   {row["validation_type"]}: {row["count"]}次触发')
                
    except Exception as e:
        print(f"❌ 分析错误: {e}")

if __name__ == "__main__":
    analyze_backtest_results()
