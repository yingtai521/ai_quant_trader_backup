"""
服务器部署就绪检查
验证所有前置条件是否满足
"""

import logging
import sys
import os

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DeploymentChecker:
    def __init__(self):
        self.checks = []
        
    def check_strategy_file(self):
        """检查策略文件"""
        try:
            from fixed_multi_coin_strategy_enhanced import TradingStrategy
            strategy = TradingStrategy()
            self.checks.append(("策略文件", "✅", "可正常导入和实例化"))
            return True
        except Exception as e:
            self.checks.append(("策略文件", "❌", f"导入失败: {e}"))
            return False
    
    def check_dependencies(self):
        """检查依赖库"""
        try:
            import pandas as pd
            import numpy as np
            import logging
            self.checks.append(("依赖库", "✅", "pandas, numpy, logging 可用"))
            return True
        except ImportError as e:
            self.checks.append(("依赖库", "❌", f"缺失依赖: {e}"))
            return False
    
    def check_parameters(self):
        """检查核心参数"""
        try:
            from fixed_multi_coin_strategy_enhanced import TradingStrategy
            strategy = TradingStrategy()
            
            params_ok = all([
                hasattr(strategy, 'balance'),
                hasattr(strategy, 'calculate_position_size'),
                hasattr(strategy, 'should_open_position')
            ])
            
            if params_ok:
                self.checks.append(("核心参数", "✅", "必要参数和方法存在"))
                return True
            else:
                self.checks.append(("核心参数", "❌", "缺少必要参数或方法"))
                return False
                
        except Exception as e:
            self.checks.append(("核心参数", "❌", f"检查失败: {e}"))
            return False
    
    def run_all_checks(self):
        """运行所有检查"""
        logger.info("🔍 开始服务器部署就绪检查...")
        
        checks = [
            self.check_strategy_file(),
            self.check_dependencies(), 
            self.check_parameters()
        ]
        
        # 生成报告
        logger.info("\n" + "="*60)
        logger.info("📋 服务器部署就绪检查报告")
        logger.info("="*60)
        
        for check_name, status, message in self.checks:
            logger.info(f"{status} {check_name}: {message}")
        
        all_passed = all(checks)
        if all_passed:
            logger.info("\n🎉 所有检查通过！可以开始服务器部署！")
            return True
        else:
            logger.info("\n⚠️ 部分检查未通过，需要修复后再部署")
            return False

if __name__ == "__main__":
    checker = DeploymentChecker()
    if checker.run_all_checks():
        logger.info("\n🚀 建议立即开始服务器部署准备！")
    else:
        logger.info("\n🔧 请先修复上述问题再继续部署")
