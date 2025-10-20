import sys
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_syntax(file_path):
    """检查Python文件语法"""
    try:
        with open(file_path, 'r') as f:
            source_code = f.read()
        
        # 尝试编译
        compile(source_code, file_path, 'exec')
        logger.info(f"✅ {file_path} 语法检查通过")
        return True
    except SyntaxError as e:
        logger.error(f"❌ {file_path} 语法错误:")
        logger.error(f"   行号: {e.lineno}")
        logger.error(f"   错误: {e.msg}")
        logger.error(f"   位置: {e.offset}")
        return False
    except Exception as e:
        logger.error(f"❌ 检查 {file_path} 时发生错误: {e}")
        return False

if __name__ == "__main__":
    files_to_check = [
        "fixed_multi_coin_strategy.py",
        "run_comprehensive_volatility_backtest_fixed.py"
    ]
    
    all_passed = True
    for file in files_to_check:
        if check_syntax(file):
            logger.info(f"🔍 {file} - 语法正确")
        else:
            all_passed = False
            logger.error(f"🔍 {file} - 需要修复语法错误")
    
    if all_passed:
        logger.info("🎉 所有文件语法检查通过！")
    else:
        logger.error("💥 有文件存在语法错误，请先修复")
