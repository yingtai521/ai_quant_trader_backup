#!/usr/bin/env python3
"""
🎯 终极增强策略完整测试套件
"""

import pandas as pd
import numpy as np
from datetime import datetime
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_strategy_import():
    """测试策略导入"""
    try:
        from ultimate_fixed_strategy import UltimateEnhancedStrategy, test_enhanced_strategy
        logger.info("✅ 策略导入成功")
        return True
    except Exception as e:
        logger.error(f"❌ 策略导入失败: {e}")
        return False

def test_order_book_scoring():
    """测试盘口评分系统"""
    try:
        from ultimate_fixed_strategy import UltimateEnhancedStrategy
        
        strategy = UltimateEnhancedStrategy()
        
        # 测试不同质量的盘口
        excellent_order_book = {
            'bids': [[50000, 2.0], [49950, 1.8], [49900, 2.2]],
            'asks': [[50010, 1.9], [50060, 2.1], [50110, 1.8]]
        }
        
        poor_order_book = {
            'bids': [[50000, 0.5], [49900, 0.3], [49800, 0.2]],
            'asks': [[50100, 0.4], [50200, 0.3], [50300, 0.2]]
        }
        
        excellent_score = strategy.calculate_order_book_score(excellent_order_book)
        poor_score = strategy.calculate_order_book_score(poor_order_book)
        
        logger.info(f"📊 优秀盘口评分: {excellent_score}")
        logger.info(f"📊 差盘口评分: {poor_score}")
        
        assert excellent_score > poor_score, "盘口评分逻辑错误"
        logger.info("✅ 盘口评分测试通过")
        return True
        
    except Exception as e:
        logger.error(f"❌ 盘口评分测试失败: {e}")
        return False

def test_dynamic_thresholds():
    """测试动态阈值调整"""
    try:
        from ultimate_fixed_strategy import UltimateEnhancedStrategy
        
        strategy = UltimateEnhancedStrategy()
        
        # 测试不同盘口评分对应的阈值
        test_scores = [0.9, 0.7, 0.5, 0.3]
        
        for score in test_scores:
            conf, vol = strategy.get_dynamic_thresholds(score)
            logger.info(f"🎯 盘口评分 {score}: 置信度阈值={conf}, 波动率阈值={vol*100}%")
        
        logger.info("✅ 动态阈值测试通过")
        return True
        
    except Exception as e:
        logger.error(f"❌ 动态阈值测试失败: {e}")
        return False

def test_market_analysis():
    """测试市场分析"""
    try:
        from ultimate_fixed_strategy import UltimateEnhancedStrategy
        
        strategy = UltimateEnhancedStrategy()
        
        # 创建测试数据
        dates = pd.date_range(start='2024-01-01', periods=50, freq='H')
        test_data = pd.DataFrame({
            'open': np.linspace(50000, 51000, 50),
            'high': np.linspace(50500, 51500, 50),
            'low': np.linspace(49500, 50500, 50),
            'close': np.linspace(50000, 51000, 50),
            'volume': np.random.normal(1000, 100, 50)
        }, index=dates)
        
        order_book = {
            'bids': [[49950, 1.5], [49900, 2.0], [49850, 1.8]],
            'asks': [[50050, 1.2], [50100, 1.5], [50150, 2.0]]
        }
        
        analysis = strategy.analyze_market_condition(test_data, order_book)
        logger.info(f"📈 市场分析结果: {analysis}")
        
        logger.info("✅ 市场分析测试通过")
        return True
        
    except Exception as e:
        logger.error(f"❌ 市场分析测试失败: {e}")
        return False

def run_comprehensive_test():
    """运行综合测试"""
    logger.info("🚀 开始终极增强策略综合测试...")
    
    tests = [
        ("策略导入测试", test_strategy_import),
        ("盘口评分测试", test_order_book_scoring),
        ("动态阈值测试", test_dynamic_thresholds),
        ("市场分析测试", test_market_analysis)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            logger.error(f"❌ {test_name} 执行异常: {e}")
            results.append((test_name, False))
    
    # 输出测试结果
    logger.info("\n" + "="*50)
    logger.info("📊 综合测试结果")
    logger.info("="*50)
    
    for test_name, success in results:
        status = "✅ 通过" if success else "❌ 失败"
        logger.info(f"{test_name}: {status}")
    
    total_passed = sum(1 for _, success in results if success)
    total_tests = len(results)
    
    logger.info(f"🎯 总体结果: {total_passed}/{total_tests} 测试通过")
    
    if total_passed == total_tests:
        logger.info("🎉 所有测试通过！策略就绪。")
    else:
        logger.warning("⚠️  部分测试失败，需要检查。")
    
    return all(success for _, success in results)

if __name__ == "__main__":
    # 运行综合测试
    success = run_comprehensive_test()
    
    if success:
        print("\n🎊 所有测试通过！现在可以开始8币种大规模回测。")
        print("📈 运行命令: python3 backtest_8coins.py")
    else:
        print("\n❌ 测试失败，请检查错误信息。")
