#!/usr/bin/env python3
"""
🐛 调试工具包
快速诊断和修复问题
"""

def debug_environment():
    print("🔧 环境诊断")
    print("=" * 40)
    
    # 检查Python版本
    import sys
    print(f"Python版本: {sys.version}")
    
    # 检查必要包
    try:
        import requests
        print("✅ requests: 已安装")
    except:
        print("❌ requests: 未安装")
    
    try:
        import numpy as np
        print("✅ numpy: 已安装")
    except:
        print("❌ numpy: 未安装")
        
    try:
        from binance.client import Client
        print("✅ binance: 已安装")
    except:
        print("❌ binance: 未安装")
    
    # 检查API密钥
    import os
    api_key = os.getenv('BINANCE_API_KEY')
    api_secret = os.getenv('BINANCE_API_SECRET')
    
    if api_key and api_secret:
        print("✅ API密钥: 已配置")
    else:
        print("❌ API密钥: 未配置")

def quick_fix_common_issues():
    print("\n🔧 常见问题快速修复")
    print("=" * 40)
    
    print("1. 如果超简版本不工作:")
    print("   - 检查网络连接")
    print("   - 验证API密钥")
    print("   - 重启终端")
    
    print("2. 如果遇到语法错误:")
    print("   - 使用超简版本重新开始")
    print("   - 避免复杂字符串格式化")
    print("   - 逐步添加功能")
    
    print("3. 如果没有交易:")
    print("   - 延长测试时间")
    print("   - 降低信号阈值")
    print("   - 检查市场波动")

if __name__ == "__main__":
    debug_environment()
    quick_fix_common_issues()
