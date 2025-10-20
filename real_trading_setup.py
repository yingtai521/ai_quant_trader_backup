#!/usr/bin/env python3
"""
实盘交易环境设置 - 从回测到实盘的完整过渡
"""

import os
import json
from datetime import datetime

class RealTradingEnvironment:
    def __init__(self):
        self.exchange = "binance"  # 首选交易所
        self.test_balance = 100    # 测试资金 100 USDT
        self.setup_status = {}
        
    def setup_environment(self):
        """设置实盘交易环境"""
        print("🚀 开始设置实盘交易环境")
        print("=" * 50)
        
        # 1. 创建配置文件
        self.create_config_files()
        
        # 2. 设置API密钥环境
        self.setup_api_environment()
        
        # 3. 创建风险控制协议
        self.create_risk_protocol()
        
        # 4. 设置监控系统
        self.setup_monitoring_system()
        
        # 5. 准备实盘测试计划
        self.create_live_test_plan()
        
        print("\n🎉 实盘环境设置完成！")
        return self.setup_status
    
    def create_config_files(self):
        """创建实盘配置文件"""
        print("📁 创建实盘配置文件...")
        
        # 主配置文件
        config = {
            "exchange": "binance",
            "test_mode": True,
            "test_balance": 100,
            "symbol": "BTCUSDT",
            "timeframe": "1h",
            "strategy": {
                "first_position_ratio": 0.005,
                "max_loss_per_trade": 0.01,
                "leverage": 100,
                "add_position_ratio": 0.4,
                "pyramid_levels": [0.005, 0.01, 0.015, 0.02, 0.025],
                "max_pyramid": 5,
                "trailing_stop_levels": {"0.03": 0.25, "0.07": 0.30},
                "consolidation_start_after": 2,
                "consolidation_exit_hours": 1
            },
            "risk_management": {
                "daily_loss_limit": 0.03,
                "max_drawdown_limit": 0.10,
                "consecutive_loss_limit": 3,
                "emergency_stop": True
            }
        }
        
        with open('trading_config.json', 'w') as f:
            json.dump(config, f, indent=2)
        
        # API配置模板
        api_template = {
            "binance": {
                "api_key": "YOUR_API_KEY_HERE",
                "api_secret": "YOUR_API_SECRET_HERE",
                "testnet": True
            }
        }
        
        with open('api_config_template.json', 'w') as f:
            json.dump(api_template, f, indent=2)
        
        self.setup_status['config_files'] = True
        print("✅ 配置文件创建完成")
    
    def setup_api_environment(self):
        """设置API环境"""
        print("\n🔑 设置API环境...")
        
        # 创建环境变量说明
        env_setup = """
# 实盘交易环境变量设置
# 将以下内容添加到您的 ~/.bashrc 或 ~/.zshrc 文件中

# Binance API配置
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_api_secret_here"
export BINANCE_TESTNET=true

# 交易配置
export TRADING_SYMBOL="BTCUSDT"
export TRADING_TIMEFRAME="1h"
export TEST_BALANCE=100

# 风险控制
export DAILY_LOSS_LIMIT=0.03
export MAX_DRAWDOWN_LIMIT=0.10
"""
        
        with open('environment_setup.txt', 'w') as f:
            f.write(env_setup)
        
        # 创建API测试脚本
        api_test_script = '''
#!/usr/bin/env python3
"""
API连接测试脚本
"""

import os
from binance.client import Client
from binance.exceptions import BinanceAPIException

def test_binance_connection():
    """测试币安API连接"""
    try:
        # 从环境变量获取API密钥
        api_key = os.getenv('BINANCE_API_KEY')
        api_secret = os.getenv('BINANCE_API_SECRET')
        testnet = os.getenv('BINANCE_TESTNET', 'true').lower() == 'true'
        
        if not api_key or not api_secret:
            print("❌ 请先设置BINANCE_API_KEY和BINANCE_API_SECRET环境变量")
            return False
        
        # 创建客户端
        client = Client(api_key, api_secret, testnet=testnet)
        
        # 测试连接
        server_time = client.get_server_time()
        account_info = client.get_account()
        
        print("✅ API连接测试成功！")
        print(f"   服务器时间: {server_time['serverTime']}")
        print(f"   账户状态: {account_info['canTrade']}")
        
        # 获取余额
        balances = [balance for balance in account_info['balances'] 
                   if float(balance['free']) > 0 or float(balance['locked']) > 0]
        
        print("   账户余额:")
        for balance in balances:
            print(f"     {balance['asset']}: 可用={balance['free']}, 锁定={balance['locked']}")
        
        return True
        
    except BinanceAPIException as e:
        print(f"❌ API连接失败: {e}")
        return False
    except Exception as e:
        print(f"❌ 连接测试异常: {e}")
        return False

if __name__ == "__main__":
    test_binance_connection()
'''
        
        with open('test_api_connection.py', 'w') as f:
            f.write(api_test_script)
        
        self.setup_status['api_environment'] = True
        print("✅ API环境设置完成")
    
    def create_risk_protocol(self):
        """创建风险控制协议"""
        print("\n🛡️ 创建风险控制协议...")
        
        risk_protocol = """
# 🛡️ 实盘交易风险控制协议

## 1. 资金管理规则
- 测试资金: 100 USDT
- 单笔最大亏损: 1% (1 USDT)
- 单日最大亏损: 3% (3 USDT)
- 总资金回撤限制: 10% (停止交易)

## 2. 交易执行规则
- 只在趋势明确时开仓
- 严格执行金字塔加仓条件
- 追踪止盈必须严格执行
- 金额止损必须无条件执行

## 3. 监控和警报规则
- 实时监控交易执行
- 亏损达到2%时发送警报
- 连续亏损3次暂停交易
- 系统异常立即停止交易

## 4. 应急处理流程
1. 单日亏损达到3% → 停止当日交易
2. 总资金回撤达到10% → 停止所有交易
3. API连接异常 → 立即平仓并停止
4. 系统错误 → 立即停止并检查日志

## 5. 性能评估标准
- 周收益率 > 2% → 继续交易
- 周收益率 0-2% → 优化参数
- 周收益率 < 0 → 停止并重新评估
"""
        
        with open('risk_protocol.md', 'w') as f:
            f.write(risk_protocol)
        
        self.setup_status['risk_protocol'] = True
        print("✅ 风险控制协议创建完成")
    
    def setup_monitoring_system(self):
        """设置监控系统"""
        print("\n📊 设置实时监控系统...")
        
        monitoring_script = '''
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
            f.write(json.dumps(log_entry) + '\\n')
    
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
        
        print("\\n📊 实时交易监控面板")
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
            print("\\n最近警报:")
            for alert in recent_alerts:
                print(f"  {alert['time'].strftime('%H:%M:%S')} - {alert['message']}")

# 创建监控实例
monitor = TradingMonitor()
print("✅ 实时监控系统已初始化")
'''
        
        with open('trading_monitor.py', 'w') as f:
            f.write(monitoring_script)
        
        self.setup_status['monitoring_system'] = True
        print("✅ 监控系统设置完成")
    
    def create_live_test_plan(self):
        """创建实盘测试计划"""
        print("\n🧪 创建实盘测试计划...")
        
        test_plan = """
# 🧪 实盘测试计划

## 阶段一：API连接测试 (第1天)
1. 设置币安测试网API
2. 测试API连接和账户信息
3. 验证订单执行功能
4. 测试错误处理和重连机制

## 阶段二：策略验证测试 (第2-3天)
1. 小资金运行策略 (10 USDT)
2. 验证开仓条件执行
3. 测试加仓逻辑
4. 验证止盈止损执行
5. 检查资金管理功能

## 阶段三：完整功能测试 (第4-5天)
1. 增加测试资金到50 USDT
2. 运行完整交易周期
3. 测试监控和警报系统
4. 验证风险控制协议
5. 性能数据收集和分析

## 阶段四：实盘准备 (第6-7天)
1. 参数优化和调整
2. 系统稳定性测试
3. 应急处理演练
4. 最终性能评估

## 成功标准
- ✅ API连接稳定可靠
- ✅ 策略逻辑正确执行
- ✅ 风险控制有效工作
- ✅ 监控系统实时准确
- ✅ 周收益率 > 2%

## 应急计划
1. 测试失败 → 回到回测环境优化
2. 系统异常 → 立即停止并诊断
3. 性能不佳 → 参数重新优化
4. 风险失控 → 暂停并重新评估
"""
        
        with open('live_test_plan.md', 'w') as f:
            f.write(test_plan)
        
        self.setup_status['test_plan'] = True
        print("✅ 实盘测试计划创建完成")

def main():
    """主执行函数"""
    print("🎯 实盘交易环境设置")
    print("=" * 60)
    
    env_setup = RealTradingEnvironment()
    status = env_setup.setup_environment()
    
    print(f"\n📋 设置完成状态:")
    for item, completed in status.items():
        status_icon = "✅" if completed else "❌"
        print(f"  {status_icon} {item}")
    
    print(f"\n🚀 下一步行动:")
    print("1. 配置币安API密钥")
    print("2. 运行API连接测试")
    print("3. 开始小资金实盘测试")
    print("4. 监控系统性能表现")
    
    print(f"\n💡 重要提醒:")
    print("• 始终使用测试网进行初期测试")
    print("• 严格限制测试资金规模")
    print("• 实时监控交易执行")
    print("• 准备好应急处理方案")

if __name__ == "__main__":
    main()
