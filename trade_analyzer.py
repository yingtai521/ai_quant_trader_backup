import json
import numpy as np
import matplotlib.pyplot as plt

def analyze_trading_patterns():
    """分析交易模式"""
    print("🔍 交易模式分析")
    print("=" * 40)
    
    # 加载数据
    try:
        with open('simple_test_data.json', 'r') as f:
            data = json.load(f)
        
        prices = [item['close'] for item in data['collected_data']]
        
        print(f"📊 分析 {len(prices)} 个价格点")
        print(f"📈 价格范围: ${min(prices):.2f} - ${max(prices):.2f}")
        print(f"📊 平均价格: ${np.mean(prices):.2f}")
        print(f"📉 价格标准差: ${np.std(prices):.2f}")
        
        # 计算波动性
        returns = [(prices[i] - prices[i-1]) / prices[i-1] for i in range(1, len(prices))]
        volatility = np.std(returns) * 100
        print(f"🎲 日波动率: {volatility:.2f}%")
        
        # 分析趋势
        if len(prices) > 10:
            first_half = np.mean(prices[:len(prices)//2])
            second_half = np.mean(prices[len(prices)//2:])
            trend = (second_half - first_half) / first_half * 100
            print(f"📈 数据趋势: {trend:.2f}%")
        
        # 交易建议
        print("\\n💡 交易建议:")
        if volatility < 1:
            print("  ⚠️ 波动率过低，建议:")
            print("     - 使用更小的阈值 (0.005-0.01)")
            print("     - 增加数据波动性")
        elif volatility > 5:
            print("  ✅ 波动率合适，建议:")
            print("     - 使用中等阈值 (0.02-0.03)")
            print("     - 设置合理的止损止盈")
        else:
            print("  📊 波动率适中，建议:")
            print("     - 使用标准阈值 (0.015-0.025)")
        
        return True
        
    except Exception as e:
        print(f"❌ 分析失败: {e}")
        return False

def check_optimal_parameters():
    """检查最优参数范围"""
    print("\\n🎯 最优参数范围分析")
    print("=" * 40)
    
    # 基于数据特征推荐参数
    recommendations = {
        "low_volatility": {
            "lookback_range": (8, 15),
            "threshold_range": (0.005, 0.015),
            "description": "低波动市场 - 使用较短回顾期和小阈值"
        },
        "medium_volatility": {
            "lookback_range": (15, 25), 
            "threshold_range": (0.015, 0.025),
            "description": "中等波动市场 - 使用标准参数"
        },
        "high_volatility": {
            "lookback_range": (20, 35),
            "threshold_range": (0.025, 0.04),
            "description": "高波动市场 - 使用较长回顾期和较大阈值"
        }
    }
    
    print("💡 基于市场类型的参数推荐:")
    for market_type, params in recommendations.items():
        print(f"  📊 {market_type}:")
        print(f"     回顾期: {params['lookback_range'][0]}-{params['lookback_range'][1]}")
        print(f"     阈值: {params['threshold_range'][0]:.3f}-{params['threshold_range'][1]:.3f}")
        print(f"     说明: {params['description']}")
        print()

if __name__ == "__main__":
    print("🎯 AI量化交易参数分析")
    print("=" * 50)
    
    if analyze_trading_patterns():
        check_optimal_parameters()
        
    print("\\n🚀 立即行动:")
    print("   1. 运行 improved_optimizer.py 获取实际交易结果")
    print("   2. 根据分析调整参数范围")
    print("   3. 开始三阶段测试流程")
