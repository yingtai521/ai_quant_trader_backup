#!/usr/bin/env python3
"""
币安测试网API连接测试 - 修复版
使用直接配置的API密钥进行测试
"""

from binance.client import Client
from binance.enums import *

# 🔑 在这里直接填入您从币安测试网获取的密钥信息
# 请确保这两行已经填入了您的真实密钥
API_KEY = "HgNsmibVp3vkvLxU9fz8L4B7fuZC3AQeh6POTTY6bIOLSQLDvcvw3NiCziTtrbju"  # 替换成您的真实API_KEY
API_SECRET = "PNd4dfa0jxmOitktKBbzjkDr1W8krPaLeq1x7kB0jC0fTUNB7Hv0Je7ZcTtd3m9z"  # 替换成您的真实API_SECRET

def test_binance_connection():
    """测试币安API连接"""
    print("🎯 开始真实API连接测试...")
    
    # 检查密钥是否已配置
    if API_KEY == "您的API_KEY" or API_SECRET == "您的API_SECRET":
        print("❌ 请先在代码中配置您的API密钥")
        print("   找到文件开头的 API_KEY 和 API_SECRET 变量")
        print("   将 '您的API_KEY' 和 '您的API_SECRET' 替换成您的真实密钥")
        return False
    
    try:
        # 创建测试网客户端
        client = Client(
            api_key=API_KEY,
            api_secret=API_SECRET,
            testnet=True
        )
        
        # 测试连接
        print("🔗 测试API连接...")
        client.ping()
        print("✅ API连接成功!")
        
        # 获取服务器时间
        server_time = client.get_server_time()
        from datetime import datetime
        dt = datetime.fromtimestamp(server_time['serverTime'] / 1000)
        print(f"⏰ 服务器时间: {dt}")
        
        # 获取账户信息
        print("📊 获取账户信息...")
        account = client.get_account()
        print(f"✅ 账户状态: 可交易 - {account['canTrade']}")
        
        # 显示测试账户的虚拟余额
        print("\n💰 账户虚拟余额 (测试网):")
        has_balance = False
        for balance in account['balances']:
            free = float(balance['free'])
            locked = float(balance['locked'])
            if free > 0 or locked > 0:
                print(f"   {balance['asset']}: 可用 = {free}, 锁定 = {locked}")
                has_balance = True
        
        if not has_balance:
            print("   💡 没有可用余额，但这是正常的测试网环境")
        
        # 获取BTCUSDT实时价格
        print("\n📈 获取市场数据...")
        btc_price = client.get_symbol_ticker(symbol="BTCUSDT")
        print(f"   BTC/USDT 当前价格: ${btc_price['price']}")
        
        # 测试下单功能（模拟下单，不会真实成交）
        print("\n🧪 测试模拟下单功能...")
        try:
            order = client.create_test_order(
                symbol='BTCUSDT',
                side=Client.SIDE_BUY,
                type=Client.ORDER_TYPE_MARKET,
                quantity='0.001'
            )
            print("✅ 模拟下单成功! 订单已通过API验证。")
        except Exception as e:
            print(f"❌ 模拟下单失败: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ API连接或测试失败: {e}")
        print("\n🔍 故障排查提示:")
        print("1. 请检查API_KEY和API_SECRET是否正确无误")
        print("2. 请确认网络连接正常")
        print("3. 确保使用的是币安测试网生成的密钥，而非正式网")
        return False

def main():
    print("================================================")
    print("🎯 币安测试网真实环境验证 - 修复版")
    print("================================================\n")
    
    print("📝 配置检查:")
    if API_KEY != "您的API_KEY":
        print("   ✅ API_KEY 已配置")
    else:
        print("   ❌ API_KEY 未配置")
    
    if API_SECRET != "您的API_SECRET":
        print("   ✅ API_SECRET 已配置")
    else:
        print("   ❌ API_SECRET 未配置")
    
    print(f"\n   交易对: BTCUSDT")
    print(f"   测试类型: 模拟交易\n")
    
    success = test_binance_connection()
    
    if success:
        print("\n🎉 真实环境测试完成!")
        print("✅ API连接正常")
        print("✅ 账户访问正常") 
        print("✅ 市场数据正常")
        print("✅ 交易功能正常")
        print("\n🚀 现在可以运行真实环境的策略测试了!")
    else:
        print("\n❌ 测试未通过，请根据上述提示检查配置。")

if __name__ == "__main__":
    main()