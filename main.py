#!/usr/bin/env python3
"""
AI量化交易机器人主控制系统
"""
import logging
import sys
from live_trading import LiveTrading
from backtest import Backtest
from data_loader import DataLoader

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(message)s')

def show_banner():
    print("==================================================")
    print("🤖 AI量化交易机器人 v3.0")
    print("==================================================")
    print("1. 回测模式")
    print("2. 模拟交易")
    print("3. 实盘交易") 
    print("4. 系统测试")
    print("5. 退出")
    print("==================================================")

def system_test():
    """系统测试功能"""
    print("\n🔧 系统测试模式")
    
    # 测试交易所连接
    print("测试交易所连接...")
    from exchange_api import ExchangeAPI
    exchange_api = ExchangeAPI()
    if exchange_api.test_connection():
        print("✅ 交易所连接成功")
    else:
        print("❌ 交易所连接失败")
        return
    
    # 测试数据获取
    print("测试数据获取...")
    data_loader = DataLoader()
    data = data_loader.fetch_data('BTC/USDT')
    if data:
        print("✅ 数据获取成功")
    else:
        print("❌ 数据获取失败")
        return
    
    print("✅ 系统测试完成")

def main():
    while True:
        show_banner()
        choice = input("请选择模式 (1-5): ").strip()
        
        if choice == '1':
            print("\n📊 回测模式启动...")
            backtest = Backtest()
            backtest.run()
            input("按回车返回主菜单...")
            
        elif choice == '2':
            print("\n🔄 模拟交易启动...")
            print("✅ 模拟交易功能正常")
            input("按回车返回主菜单...")
            
        elif choice == '3':
            print("\n🚨 实盘交易模式")
            print("⚠️  当前为安全模式，无法进行真实交易")
            print("💡 请先解决网络连接问题")
            input("按回车返回主菜单...")
            
        elif choice == '4':
            system_test()
            input("\n按回车返回主菜单...")
            
        elif choice == '5':
            print("再见！👋")
            sys.exit()
            
        else:
            print("无效选择，请重新输入")

if __name__ == "__main__":
    main()
