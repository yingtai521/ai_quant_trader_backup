import json
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
import warnings
warnings.filterwarnings('ignore')

print("🤖 AI优化监控系统")
print("=" * 50)

class AIOptimizationMonitor:
    def __init__(self):
        self.optimization_history = []
        self.performance_data = []
    
    def load_optimization_results(self, results_file='comprehensive_optimization_results.json'):
        """加载优化结果"""
        try:
            with open(results_file, 'r') as f:
                data = json.load(f)
            
            self.performance_data = data.get('all_results', [])
            print(f"✅ 加载 {len(self.performance_data)} 条优化记录")
            return True
        except:
            print("❌ 无法加载优化结果")
            return False
    
    def prepare_ai_training_data(self):
        """准备AI训练数据"""
        print("📊 准备AI训练数据...")
        
        features = []
        targets = []
        
        for result in self.performance_data:
            if result['total_trades'] > 10:  # 只使用有足够交易的数据
                params = result['parameters']
                
                # 特征: 参数组合
                feature = [
                    params['lookback'],
                    params['threshold'],
                    params['stop_loss'],
                    params['take_profit']
                ]
                
                # 目标: 年化收益率
                target = result['annual_return']
                
                features.append(feature)
                targets.append(target)
        
        if len(features) < 10:
            print("❌ 训练数据不足")
            return None, None
        
        return np.array(features), np.array(targets)
    
    def train_ai_model(self):
        """训练AI模型预测最佳参数"""
        print("🤖 训练AI参数优化模型...")
        
        X, y = self.prepare_ai_training_data()
        
        if X is None:
            return None
        
        # 分割训练测试集
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # 训练随机森林模型
        model = RandomForestRegressor(n_estimators=100, random_state=42)
        model.fit(X_train, y_train)
        
        # 评估模型
        train_score = model.score(X_train, y_train)
        test_score = model.score(X_test, y_test)
        
        print(f"✅ 模型训练完成")
        print(f"   训练集R²: {train_score:.3f}")
        print(f"   测试集R²: {test_score:.3f}")
        
        return model
    
    def ai_parameter_suggestion(self, model, param_ranges):
        """AI参数建议"""
        print("🎯 AI参数建议...")
        
        # 生成所有可能的参数组合
        all_combinations = []
        param_names = ['lookback', 'threshold', 'stop_loss', 'take_profit']
        
        for lookback in param_ranges['lookback']:
            for threshold in param_ranges['threshold']:
                for stop_loss in param_ranges['stop_loss']:
                    for take_profit in param_ranges['take_profit']:
                        all_combinations.append([lookback, threshold, stop_loss, take_profit])
        
        # 使用AI模型预测每个组合的收益
        predictions = model.predict(all_combinations)
        
        # 找到预测收益最高的组合
        best_idx = np.argmax(predictions)
        best_params = {
            'lookback': all_combinations[best_idx][0],
            'threshold': all_combinations[best_idx][1],
            'stop_loss': all_combinations[best_idx][2],
            'take_profit': all_combinations[best_idx][3]
        }
        
        print(f"🤖 AI推荐参数:")
        print(f"   回顾期: {best_params['lookback']}")
        print(f"   阈值: {best_params['threshold']:.3f}")
        print(f"   止损: {best_params['stop_loss']:.1%}")
        print(f"   止盈: {best_params['take_profit']:.1%}")
        print(f"   预测年化收益: {predictions[best_idx]:.2f}%")
        
        return best_params
    
    def risk_analysis(self, results):
        """风险分析"""
        print("\n📉 风险分析")
        print("=" * 30)
        
        if not results:
            return
        
        # 计算平均回撤
        drawdowns = [r['max_drawdown'] for r in results if 'max_drawdown' in r]
        avg_drawdown = np.mean(drawdowns) if drawdowns else 0
        
        # 计算收益稳定性
        returns = [r['annual_return'] for r in results if 'annual_return' in r]
        return_std = np.std(returns) if returns else 0
        
        # 胜率分析
        win_rates = [r['win_rate'] for r in results if 'win_rate' in r]
        avg_win_rate = np.mean(win_rates) if win_rates else 0
        
        print(f"📊 风险指标:")
        print(f"   平均最大回撤: {avg_drawdown:.2f}%")
        print(f"   收益波动率: {return_std:.2f}%")
        print(f"   平均胜率: {avg_win_rate:.1f}%")
        
        # 风险评估
        if avg_drawdown < 5:
            risk_level = "低风险"
        elif avg_drawdown < 10:
            risk_level = "中风险"
        else:
            risk_level = "高风险"
        
        print(f"🎯 风险评估: {risk_level}")
    
    def monthly_performance_target(self, current_return, target_return=10):
        """月度性能目标分析"""
        print(f"\n🎯 月度性能目标分析")
        print("=" * 40)
        
        monthly_target = target_return / 12  # 月化目标
        
        if current_return >= monthly_target:
            status = "✅ 达标"
        else:
            status = "❌ 未达标"
        
        print(f"   当前月化收益: {current_return/12:.2f}%")
        print(f"   目标月化收益: {monthly_target:.2f}%")
        print(f"   状态: {status}")
        
        if current_return < target_return:
            improvement_needed = target_return - current_return
            print(f"💡 需要提升: {improvement_needed:.2f}%")

def main():
    monitor = AIOptimizationMonitor()
    
    # 加载优化结果
    if monitor.load_optimization_results():
        # 风险分析
        monitor.risk_analysis(monitor.performance_data)
        
        # 训练AI模型
        model = monitor.train_ai_model()
        
        if model:
            # 定义参数搜索范围
            param_ranges = {
                'lookback': [8, 12, 16, 20, 24],
                'threshold': [0.008, 0.012, 0.016, 0.020, 0.024],
                'stop_loss': [0.008, 0.012, 0.016],
                'take_profit': [0.016, 0.020, 0.024, 0.028]
            }
            
            # AI参数建议
            best_params = monitor.ai_parameter_suggestion(model, param_ranges)
            
            # 月度目标分析
            if monitor.performance_data:
                best_return = max([r['annual_return'] for r in monitor.performance_data])
                monitor.monthly_performance_target(best_return, 10)
        
        print(f"\n🚀 AI优化完成!")
        print("下一步: 使用AI推荐的参数进行实盘测试")

if __name__ == "__main__":
    main()
