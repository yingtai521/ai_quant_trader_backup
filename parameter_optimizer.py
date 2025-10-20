#!/usr/bin/env python3
"""
🔧 参数调优工具
帮助找到最佳评分权重
"""

def optimize_parameters():
    print("🔧 智能评分参数调优")
    print("=" * 50)
    
    # 不同市场状况下的推荐权重
    market_conditions = {
        "平静市场": {
            "technical": 0.3,
            "orderbook": 0.4, 
            "volatility": 0.2,
            "trend": 0.1,
            "description": "盘口信息更重要，技术指标辅助"
        },
        "波动市场": {
            "technical": 0.4, 
            "orderbook": 0.2,
            "volatility": 0.3,
            "trend": 0.1,
            "description": "技术指标主导，波动率权重增加"
        },
        "趋势市场": {
            "technical": 0.3,
            "orderbook": 0.2,
            "volatility": 0.2, 
            "trend": 0.3,
            "description": "趋势权重增加，跟随大势"
        },
        "平衡市场": {
            "technical": 0.25,
            "orderbook": 0.25,
            "volatility": 0.25,
            "trend": 0.25,
            "description": "各维度均衡考虑"
        }
    }
    
    print("📊 不同市场状况的推荐权重:")
    for condition, params in market_conditions.items():
        print(f"\n🎯 {condition}:")
        print(f"   技术: {params['technical']} | 盘口: {params['orderbook']} | 波动: {params['volatility']} | 趋势: {params['trend']}")
        print(f"   💡 {params['description']}")
    
    print(f"\n🔧 快速调整建议:")
    print("   如果交易太少 → 降低置信度阈值到 0.5")
    print("   如果假信号多 → 提高置信度阈值到 0.6") 
    print("   如果错过机会 → 增加盘口权重到 0.4")
    print("   如果波动敏感 → 调整波动率评分算法")

def show_optimization_process():
    print("\n🔄 参数优化流程")
    print("=" * 40)
    print("1. 运行基础测试，记录交易次数")
    print("2. 调整一个参数 (如盘口权重)")
    print("3. 再次测试，比较结果") 
    print("4. 重复直到找到最佳组合")
    print("5. 在不同市场条件下验证")

if __name__ == "__main__":
    optimize_parameters()
    show_optimization_process()
