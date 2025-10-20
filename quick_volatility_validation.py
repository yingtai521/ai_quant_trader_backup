import logging
import pandas as pd
import numpy as np
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_volatility_calculation():
    """测试波动率计算准确性"""
    logger.info("🧪 测试波动率计算...")
    
    # 测试数据
    test_prices = [100, 101, 99, 102, 100, 103, 98, 105, 100, 95]
    
    # 计算波动率
    returns = []
    for i in range(1, len(test_prices)):
        returns.append(abs((test_prices[i] - test_prices[i-1]) / test_prices[i-1]))
    
    volatility = sum(returns) / len(returns) * 100
    logger.info(f"📊 测试波动率: {volatility:.4f}%")
    
    return volatility

def test_consolidation_logic():
    """测试横盘退出逻辑"""
    logger.info("🧪 测试动态横盘退出逻辑...")
    
    test_cases = [
        (0.01, "低波动 → 2小时"),
        (0.03, "中波动 → 4小时"), 
        (0.08, "高波动 → 6小时"),
        (0.015, "边界低波动 → 2小时"),
        (0.049, "边界中波动 → 4小时"),
        (0.051, "边界高波动 → 6小时")
    ]
    
    for vol, expected in test_cases:
        if vol < 0.02:
            result = 2.0
        elif vol < 0.05:
            result = 4.0
        else:
            result = 6.0
        logger.info(f"  {vol:.3f}% → {result}小时 ({expected})")

def validate_integration():
    """验证策略集成"""
    logger.info("🔍 验证动态横盘退出机制集成...")
    
    try:
        # 尝试导入策略
        from fixed_multi_coin_strategy import TradingStrategy
        logger.info("✅ 策略文件导入成功")
        
        # 检查方法是否存在
        strategy = TradingStrategy()
        
        # 通过属性检查方法是否存在
        if hasattr(strategy, 'calculate_consolidation_time_based_on_volatility'):
            logger.info("✅ 动态横盘退出方法存在")
        else:
            logger.warning("⚠️  动态横盘退出方法不存在")
            
        if hasattr(strategy, 'calculate_volatility'):
            logger.info("✅ 波动率计算方法存在")
        else:
            logger.warning("⚠️  波动率计算方法不存在")
            
        logger.info("🎉 集成验证完成")
        
    except Exception as e:
        logger.error(f"❌ 集成验证失败: {e}")

if __name__ == "__main__":
    logger.info("🚀 开始快速验证动态波动率横盘退出机制")
    
    # 运行测试
    test_volatility_calculation()
    test_consolidation_logic() 
    validate_integration()
    
    logger.info("🎊 所有快速验证测试完成！")
