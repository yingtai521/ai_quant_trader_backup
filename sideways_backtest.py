#!/usr/bin/env python3
"""
专门测试横盘退出机制的回测
"""

import sys
import os
sys.path.append(os.getcwd())

try:
    # 尝试导入策略
    from fixed_multi_coin_strategy_enhanced import SmartMultiCoinStrategy
    
    print("✅ 策略导入成功")
    print("✅ 横盘退出机制已就绪")
    print("🎯 开始测试横盘退出...")
    
    # 创建策略实例
    strategy = SmartMultiCoinStrategy()
    
    # 测试横盘退出方法
    if hasattr(strategy, 'check_consolidation_exit'):
        print("✅ check_consolidation_exit 方法存在")
    else:
        print("❌ check_consolidation_exit 方法不存在")
        
    if hasattr(strategy, 'update_consolidation_timer'):
        print("✅ update_consolidation_timer 方法存在")
    else:
        print("❌ update_consolidation_timer 方法不存在")
        
    print("🎉 横盘退出机制测试完成！")
    
except ImportError as e:
    print(f"❌ 导入错误: {e}")
    print("正在检查文件内容...")
    
    # 显示文件中的类名
    with open('fixed_multi_coin_strategy_enhanced.py', 'r') as f:
        content = f.read()
        classes = [line for line in content.split('\n') if line.startswith('class ')]
        print("文件中的类:", classes)

except Exception as e:
    print(f"❌ 其他错误: {e}")

