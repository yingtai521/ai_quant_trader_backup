
"""
配置兼容性补丁
解决从config直接导入SIDEWAYS_EXIT_CONFIG和RISK_CONFIG的问题
"""

from config import config

# 提供直接导入的兼容性
SIDEWAYS_EXIT_CONFIG = config.SIDEWAYS_EXIT_CONFIG
RISK_CONFIG = config.RISK_CONFIG

print("✅ 配置兼容性补丁已加载")
