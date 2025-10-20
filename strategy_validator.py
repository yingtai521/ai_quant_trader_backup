import json
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class StrategyValidator:
    def __init__(self, results_file='large_scale_validation_results.json'):
        self.results_file = results_file
        self.results = None
        
    def load_results(self):
        """加载回测结果"""
        try:
            with open(self.results_file, 'r') as f:
                self.results = json.load(f)
            logger.info(f"✅ 成功加载验证结果: {self.results_file}")
            return True
        except Exception as e:
            logger.error(f"❌ 加载结果失败: {e}")
            return False
    
    def validate_category(self, category_name, max_allowed_errors=0):
        """验证特定类别的错误"""
        if not self.results:
            return False
            
        errors = self.results.get(category_name, [])
        error_count = len(errors)
        
        if error_count <= max_allowed_errors:
            logger.info(f"✅ {category_name}: 通过 ({error_count}个错误)")
            return True
        else:
            logger.error(f"❌ {category_name}: 失败 ({error_count}个错误, 允许{max_allowed_errors}个)")
            return False
    
    def comprehensive_validation(self):
        """全面验证策略执行"""
        logger.info("🎯 开始全面策略执行验证")
        
        if not self.load_results():
            return False
        
        validation_passed = True
        
        # 开仓验证 - 必须100%准确
        if not self.validate_category("opening_errors", 0):
            validation_passed = False
        
        # 止损验证 - 必须100%准确  
        if not self.validate_category("stoploss_errors", 0):
            validation_passed = False
        
        # 加仓验证 - 允许少量计算误差
        if not self.validate_category("add_position_errors", 2):
            validation_passed = False
        
        # 止盈验证 - 必须100%准确
        if not self.validate_category("take_profit_errors", 0):
            validation_passed = False
        
        # 横盘退出验证 - 必须100%准确
        if not self.validate_category("consolidation_errors", 0):
            validation_passed = False
        
        # 参数违反验证 - 必须100%准确
        if not self.validate_category("parameter_violations", 0):
            validation_passed = False
        
        # 最终结论
        logger.info("\n" + "="*60)
        if validation_passed:
            logger.info("🎉 策略执行验证: 完全通过!")
            logger.info("✅ 所有关键参数都被严格执行")
            logger.info("✅ 横盘退出机制工作正常") 
            logger.info("✅ 准备进入实盘测试阶段")
        else:
            logger.error("❌ 策略执行验证: 发现重大问题!")
            logger.error("⚠️ 需要修复问题后再进行实盘测试")
        
        return validation_passed

if __name__ == "__main__":
    validator = StrategyValidator()
    validator.comprehensive_validation()
