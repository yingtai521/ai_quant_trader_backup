import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

def analyze_realistic_results():
    print("📊 真实回测深度分析报告")
    print("=" * 60)
    
    try:
        # 读取交易记录
        trades_df = pd.read_csv('realistic_trade_log.csv')
        trades_df['entry_time'] = pd.to_datetime(trades_df['entry_time'])
        trades_df['exit_time'] = pd.to_datetime(trades_df['exit_time'])
        
        # 基本统计
        total_trades = len(trades_df)
        total_profit = trades_df['profit'].sum()
        win_rate = (len(trades_df[trades_df['profit'] > 0]) / total_trades) * 100
        
        print(f"💰 基本表现:")
        print(f"  总交易次数: {total_trades}")
        print(f"  总收益: ${total_profit:.2f}")
        print(f"  胜率: {win_rate:.1f}%")
        
        # 止损分析
        stop_loss_trades = trades_df[trades_df['exit_reason'] == 'stop_loss']
        if len(stop_loss_trades) > 0:
            print(f"\n🔴 止损分析:")
            print(f"  止损次数: {len(stop_loss_trades)}")
            print(f"  平均止损金额: ${stop_loss_trades['profit'].mean():.2f}")
            print(f"  平均止损比例: {stop_loss_trades['profit_pct'].mean():.2f}%")
            print(f"  止损金额分布:")
            for pct in [10, 25, 50, 75, 90]:
                value = stop_loss_trades['profit_pct'].quantile(pct/100)
                print(f"    {pct}%分位: {value:.2f}%")
        
        # 追踪止盈分析
        trailing_trades = trades_df[trades_df['exit_reason'] == 'trailing_stop']
        if len(trailing_trades) > 0:
            print(f"\n🟢 追踪止盈分析:")
            print(f"  止盈次数: {len(trailing_trades)}")
            print(f"  平均止盈金额: ${trailing_trades['profit'].mean():.2f}")
            print(f"  平均止盈比例: {trailing_trades['profit_pct'].mean():.2f}%")
        
        # 盘口数据效果
        print(f"\n📈 盘口数据效果:")
        high_score_trades = trades_df[trades_df['orderbook_score_at_entry'] > 0.6]
        low_score_trades = trades_df[trades_df['orderbook_score_at_entry'] <= 0.6]
        
        if len(high_score_trades) > 0:
            high_score_win_rate = (len(high_score_trades[high_score_trades['profit'] > 0]) / len(high_score_trades)) * 100
            print(f"  高盘口评分(>0.6)交易胜率: {high_score_win_rate:.1f}%")
        
        if len(low_score_trades) > 0:
            low_score_win_rate = (len(low_score_trades[low_score_trades['profit'] > 0]) / len(low_score_trades)) * 100
            print(f"  低盘口评分(≤0.6)交易胜率: {low_score_win_rate:.1f}%")
        
        # 加仓效果分析
        print(f"\n📊 加仓效果分析:")
        for scaling_count in range(0, 6):
            scaled_trades = trades_df[trades_df['scaling_count'] == scaling_count]
            if len(scaled_trades) > 0:
                avg_profit = scaled_trades['profit'].mean()
                win_rate = (len(scaled_trades[scaled_trades['profit'] > 0]) / len(scaled_trades)) * 100
                print(f"  {scaling_count}次加仓: {len(scaled_trades)}次交易, 平均盈亏: ${avg_profit:.2f}, 胜率: {win_rate:.1f}%")
        
        # 每日表现分析
        print(f"\n📅 每日表现:")
        trades_df['date'] = trades_df['exit_time'].dt.date
        daily_stats = trades_df.groupby('date').agg({
            'profit': ['sum', 'count'],
            'profit_pct': 'mean'
        }).round(2)
        
        daily_stats.columns = ['每日盈亏', '交易次数', '平均盈亏比例']
        print(daily_stats)
        
        # 风险指标
        print(f"\n⚠️ 风险指标:")
        max_loss = trades_df['profit'].min()
        std_profit = trades_df['profit'].std()
        profit_range = trades_df['profit'].max() - trades_df['profit'].min()
        
        print(f"  最大单笔亏损: ${max_loss:.2f}")
        print(f"  收益标准差: ${std_profit:.2f}")
        print(f"  收益波动范围: ${profit_range:.2f}")
        
        # 保存详细分析
        analysis_report = {
            'total_trades': total_trades,
            'total_profit': total_profit,
            'win_rate': win_rate,
            'avg_trade_profit': trades_df['profit'].mean(),
            'max_single_loss': max_loss,
            'stop_loss_count': len(stop_loss_trades),
            'trailing_stop_count': len(trailing_trades)
        }
        
        analysis_df = pd.DataFrame([analysis_report])
        analysis_df.to_csv('detailed_analysis_report.csv', index=False)
        
        print(f"\n💾 详细分析报告已保存")
        
    except Exception as e:
        print(f"❌ 分析错误: {e}")

if __name__ == "__main__":
    analyze_realistic_results()
