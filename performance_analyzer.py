#!/usr/bin/env python3
"""
实盘性能分析工具 - 评估策略表现并优化参数
"""

import json
import pandas as pd
import numpy as np
from datetime import datetime

class PerformanceAnalyzer:
    def __init__(self):
        self.analysis_results = {}
    
    def load_test_data(self, report_file='live_test_report.json', log_file='trading_log.jsonl'):
        """加载测试数据"""
        try:
            with open(report_file, 'r') as f:
                self.test_report = json.load(f)
        except FileNotFoundError:
            print(f"❌ 测试报告文件不存在: {report_file}")
            self.test_report = {}
        
        # 加载交易日志
        self.trades = []
        try:
            with open(log_file, 'r') as f:
                for line in f:
                    self.trades.append(json.loads(line.strip()))
        except FileNotFoundError:
            print(f"❌ 交易日志文件不存在: {log_file}")
        
        return len(self.trades) > 0
    
    def analyze_performance(self):
        """分析策略表现"""
        print("📊 分析策略表现...")
        
        if not self.trades:
            print("❌ 没有交易数据可供分析")
            return
        
        # 基础统计
        profits = [t['profit'] for t in self.trades]
        balances = [t['balance'] for t in self.trades]
        
        self.analysis_results = {
            'total_trades': len(self.trades),
            'win_rate': len([p for p in profits if p > 0]) / len(profits),
            'total_profit': sum(profits),
            'avg_profit': np.mean(profits),
            'std_profit': np.std(profits),
            'max_profit': max(profits) if profits else 0,
            'min_profit': min(profits) if profits else 0,
            'profit_factor': self.calculate_profit_factor(profits),
            'sharpe_ratio': self.calculate_sharpe_ratio(profits),
            'max_drawdown': self.calculate_max_drawdown(balances),
            'avg_trade_duration': self.calculate_avg_trade_duration()
        }
        
        return self.analysis_results
    
    def calculate_profit_factor(self, profits):
        """计算盈亏比"""
        gross_profit = sum([p for p in profits if p > 0])
        gross_loss = abs(sum([p for p in profits if p < 0]))
        
        return gross_profit / gross_loss if gross_loss > 0 else float('inf')
    
    def calculate_sharpe_ratio(self, profits):
        """计算夏普比率"""
        if len(profits) < 2:
            return 0
        
        returns = [p / 100 for p in profits]  # 假设初始资金100
        avg_return = np.mean(returns)
        std_return = np.std(returns)
        
        return (avg_return / std_return) * np.sqrt(365) if std_return > 0 else 0
    
    def calculate_max_drawdown(self, balances):
        """计算最大回撤"""
        peak = balances[0]
        max_dd = 0
        
        for balance in balances:
            if balance > peak:
                peak = balance
            dd = (peak - balance) / peak
            if dd > max_dd:
                max_dd = dd
        
        return max_dd
    
    def calculate_avg_trade_duration(self):
        """计算平均交易持续时间"""
        if len(self.trades) < 2:
            return 0
        
        # 这里需要实际的交易时间数据
        # 简化处理，返回模拟值
        return 30  # 分钟
    
    def identify_issues(self):
        """识别策略问题"""
        issues = []
        
        # 分析亏损交易模式
        loss_trades = [t for t in self.trades if t['profit'] < 0]
        if loss_trades:
            avg_loss = np.mean([t['profit'] for t in loss_trades])
            max_loss = min([t['profit'] for t in loss_trades])
            
            if avg_loss < -1:  # 平均亏损超过1美元
                issues.append({
                    'type': 'large_avg_loss',
                    'description': f'平均亏损金额较大: ${avg_loss:.2f}',
                    'suggestion': '考虑收紧止损或优化开仓条件'
                })
            
            if max_loss < -5:  # 最大亏损超过5美元
                issues.append({
                    'type': 'large_single_loss', 
                    'description': f'存在大额亏损交易: ${max_loss:.2f}',
                    'suggestion': '检查止损执行和仓位管理'
                })
        
        # 分析胜率和盈亏比
        if self.analysis_results['win_rate'] > 0.8 and self.analysis_results['profit_factor'] < 1.2:
            issues.append({
                'type': 'high_winrate_low_profitfactor',
                'description': '高胜率但盈亏比较低，可能过早止盈',
                'suggestion': '考虑放宽止盈条件，让盈利单充分发展'
            })
        
        # 分析交易频率
        if self.analysis_results['total_trades'] > 50:  # 假设测试期间
            issues.append({
                'type': 'high_trading_frequency',
                'description': '交易频率较高，可能过度交易',
                'suggestion': '加强开仓过滤条件，减少无效交易'
            })
        
        return issues
    
    def generate_optimization_suggestions(self):
        """生成优化建议"""
        suggestions = []
        results = self.analysis_results
        
        # 基于胜率的建议
        if results['win_rate'] < 0.4:
            suggestions.append("🔧 胜率较低，建议加强趋势过滤或调整移动平均参数")
        elif results['win_rate'] > 0.8:
            suggestions.append("🎯 胜率很高，可以考虑放宽止盈让盈利奔跑")
        
        # 基于盈亏比的建议
        if results['profit_factor'] < 1.0:
            suggestions.append("⚠️  盈亏比小于1，需要优化止损止盈策略")
        elif results['profit_factor'] > 2.0:
            suggestions.append("✅ 盈亏比优秀，当前参数表现良好")
        
        # 基于回撤的建议
        if results['max_drawdown'] > 0.05:
            suggestions.append("🛡️ 回撤较大，建议降低仓位或加强风险控制")
        
        # 基于交易频率的建议
        if results['total_trades'] > 100:
            suggestions.append("⚡ 交易频率较高，考虑增加开仓条件过滤")
        
        return suggestions
    
    def generate_report(self):
        """生成分析报告"""
        if not self.analysis_results:
            self.analyze_performance()
        
        issues = self.identify_issues()
        suggestions = self.generate_optimization_suggestions()
        
        report = {
            'analysis_date': datetime.now().isoformat(),
            'performance_metrics': self.analysis_results,
            'identified_issues': issues,
            'optimization_suggestions': suggestions,
            'overall_rating': self.calculate_overall_rating()
        }
        
        with open('performance_analysis.json', 'w') as f:
            json.dump(report, f, indent=2)
        
        # 打印报告
        print("\n📈 策略性能分析报告")
        print("=" * 50)
        
        metrics = self.analysis_results
        print(f"交易次数: {metrics['total_trades']}")
        print(f"胜率: {metrics['win_rate']:.1%}")
        print(f"总盈亏: ${metrics['total_profit']:.2f}")
        print(f"平均盈亏: ${metrics['avg_profit']:.2f}")
        print(f"盈亏比: {metrics['profit_factor']:.2f}")
        print(f"夏普比率: {metrics['sharpe_ratio']:.2f}")
        print(f"最大回撤: {metrics['max_drawdown']:.1%}")
        
        print(f"\n🔍 识别问题 ({len(issues)}个):")
        for issue in issues:
            print(f"  • {issue['description']}")
            print(f"    建议: {issue['suggestion']}")
        
        print(f"\n💡 优化建议 ({len(suggestions)}个):")
        for suggestion in suggestions:
            print(f"  • {suggestion}")
        
        print(f"\n🎯 综合评级: {report['overall_rating']}")
        
        return report
    
    def calculate_overall_rating(self):
        """计算综合评级"""
        metrics = self.analysis_results
        
        score = 0
        # 胜率评分
        if metrics['win_rate'] > 0.7:
            score += 2
        elif metrics['win_rate'] > 0.5:
            score += 1
        
        # 盈亏比评分
        if metrics['profit_factor'] > 2.0:
            score += 2
        elif metrics['profit_factor'] > 1.2:
            score += 1
        
        # 回撤评分
        if metrics['max_drawdown'] < 0.02:
            score += 2
        elif metrics['max_drawdown'] < 0.05:
            score += 1
        
        if score >= 5:
            return "优秀 🎉"
        elif score >= 3:
            return "良好 ✅"
        elif score >= 1:
            return "一般 ⚠️"
        else:
            return "需要优化 🔧"

def main():
    """主分析函数"""
    print("🎯 实盘性能分析")
    print("=" * 50)
    
    analyzer = PerformanceAnalyzer()
    
    if analyzer.load_test_data():
        analyzer.analyze_performance()
        analyzer.generate_report()
        
        print(f"\n🚀 下一步行动:")
        print("根据分析结果优化策略参数")
        print("重新运行实盘测试验证改进效果")
        print("逐步增加测试资金规模")
    else:
        print("❌ 无法加载测试数据，请先运行实盘测试")

if __name__ == "__main__":
    main()
