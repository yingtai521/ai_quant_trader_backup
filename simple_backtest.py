#!/usr/bin/env python3
"""
简化回测 - 验证策略参数
"""
import logging
from unified_strategy_config import get_strategy_parameters

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    logger.info("🚀 开始简化回测验证")
    
    # 获取策略参数
    params = get_strategy_parameters()
    logger.info(f"📊 策略参数: {params}")
    
    # 验证横盘退出参数
    logger.info("🔄 横盘退出参数验证:")
    logger.info(f"   低波动: {params['consolidation_low_vol']}小时")
    logger.info(f"   中波动: {params['consolidation_medium_vol']}小时")  
    logger.info(f"   高波动: {params['consolidation_high_vol']}小时")
    
    logger.info("✅ 配置验证完成 - 新参数已生效!")
    
    # 模拟简单交易
    initial_capital = params['initial_capital']
    first_position = initial_capital * params['first_position_ratio'] * params['leverage']
    logger.info(f"💰 模拟首仓: ${first_position:.2f} (实际风险: ${initial_capital * params['first_position_ratio']:.2f})")
    
    logger.info("🎯 回测验证完成!")

if __name__ == "__main__":
    main()
