
#!/usr/bin/env python3
"""
实时交易监控系统
"""

import time
import json
from datetime import datetime, timedelta

class TradingMonitor:
    def __init__(self):
        self.metrics = {
            'start_time': datetime.now(),
            'total_trades': 0,
            'winning_trades': 0,
            'total_profit': 0,
            'current_balance': 100,
            'daily_profit': 0,
            'consecutive_losses': 0,
            'max_drawdown': 0,
            'alerts': []
        }
        
    def update_trade(self, trade_result):
        """更新交易结果"""
        self.metrics['total_trades'] += 1
        self.metrics['current_balance'] += trade_result['profit']
        self.metrics['total_profit'] += trade_result['profit']
        self.metrics['daily_profit'] += trade_result['profit']
        
        if trade_result['profit'] > 0:
            self.metrics['winning_trades'] += 1
            self.metrics['consecutive_losses'] = 0
        else:
            self.metrics['consecutive_losses'] += 1
        
        # 检查警报条件
        self.check_alerts(trade_result)
        
        # 记录交易
        self.log_trade(trade_result)
        
    def check_alerts(self, trade_result):
        """检查警报条件"""
        # 连续亏损警报
        if self.metrics['consecutive_losses'] >= 3:
            alert = {
                'time': datetime.now(),
                'type': 'consecutive_losses',
                'message': f"连续亏损{self.metrics['consecutive_losses']}次，建议暂停交易",
                'level': 'warning'
            }
            self.metrics['alerts'].append(alert)
            print(f"⚠️  警报: {alert['message']}")
        
        # 单日亏损警报
        if self.metrics['daily_profit'] < -3:  # 3%亏损
            alert = {
                'time': datetime.now(),
                'type': 'daily_loss',
                'message': f"单日亏损达到{abs(self.metrics['daily_profit']):.2f}%，停止今日交易",
                'level': 'critical'
            }
            self.metrics['alerts'].append(alert)
            print(f"🚨 紧急警报: {alert['message']}")
        
        # 回撤警报
        peak_balance = 100  # 初始资金
        current_drawdown = (peak_balance - self.metrics['current_balance']) / peak_balance
        if current_drawdown > self.metrics['max_drawdown']:
            self.metrics['max_drawdown'] = current_drawdown
        
        if current_drawdown >= 0.10:  # 10%回撤
            alert = {
                'time': datetime.now(),
                'type': 'max_drawdown',
                'message': f"最大回撤达到{current_drawdown*100:.1f}%，停止所有交易",
                'level': 'critical'
            }
            self.metrics['alerts'].append(alert)
            print(f"🚨 紧急警报: {alert['message']}")
    
    def log_trade(self, trade_result):
        """记录交易日志"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'trade_id': self.metrics['total_trades'],
            'type': trade_result.get('type', 'unknown'),
            'profit': trade_result['profit'],
            'balance': self.metrics['current_balance'],
            'consecutive_losses': self.metrics['consecutive_losses']
        }
        
        # 写入日志文件
        with open('trading_log.jsonl', 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
    
    def generate_report(self):
        """生成监控报告"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'running_time': str(datetime.now() - self.metrics['start_time']),
            'total_trades': self.metrics['total_trades'],
            'win_rate': self.metrics['winning_trades'] / self.metrics['total_trades'] if self.metrics['total_trades'] > 0 else 0,
            'total_profit': self.metrics['total_profit'],
            'current_balance': self.metrics['current_balance'],
            'daily_profit': self.metrics['daily_profit'],
            'max_drawdown': self.metrics['max_drawdown'],
            'active_alerts': len([a for a in self.metrics['alerts'] if a['level'] in ['warning', 'critical']])
        }
        
        with open('monitoring_report.json', 'w') as f:
            json.dump(report, f, indent=2)
        
        return report
    
    def display_dashboard(self):
        """显示监控面板"""
        win_rate = self.metrics['winning_trades'] / self.metrics['total_trades'] if self.metrics['total_trades'] > 0 else 0
        
        print("\n📊 实时交易监控面板")
        print("=" * 40)
        print(f"运行时间: {datetime.now() - self.metrics['start_time']}")
        print(f"总交易次数: {self.metrics['total_trades']}")
        print(f"胜率: {win_rate:.1%}")
        print(f"总盈利: ${self.metrics['total_profit']:.2f}")
        print(f"当前资金: ${self.metrics['current_balance']:.2f}")
        print(f"当日盈亏: ${self.metrics['daily_profit']:.2f}")
        print(f"最大回撤: {self.metrics['max_drawdown']:.1%}")
        print(f"连续亏损: {self.metrics['consecutive_losses']}次")
        print(f"活跃警报: {len(self.metrics['alerts'])}个")
        
        # 显示最近警报
        recent_alerts = self.metrics['alerts'][-3:]  # 最近3个警报
        if recent_alerts:
            print("\n最近警报:")
            for alert in recent_alerts:
                print(f"  {alert['time'].strftime('%H:%M:%S')} - {alert['message']}")

# 创建监控实例
monitor = TradingMonitor()
print("✅ 实时监控系统已初始化")
