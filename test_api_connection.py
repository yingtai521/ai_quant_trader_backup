
#!/usr/bin/env python3
"""
API连接测试脚本
"""

import os
from binance.client import Client
from binance.exceptions import BinanceAPIException

def test_binance_connection():
    """测试币安API连接"""
    try:
        # 从环境变量获取API密钥
        api_key = os.getenv('BINANCE_API_KEY')
        api_secret = os.getenv('BINANCE_API_SECRET')
        testnet = os.getenv('BINANCE_TESTNET', 'true').lower() == 'true'
        
        if not api_key or not api_secret:
            print("❌ 请先设置BINANCE_API_KEY和BINANCE_API_SECRET环境变量")
            return False
        
        # 创建客户端
        client = Client(api_key, api_secret, testnet=testnet)
        
        # 测试连接
        server_time = client.get_server_time()
        account_info = client.get_account()
        
        print("✅ API连接测试成功！")
        print(f"   服务器时间: {server_time['serverTime']}")
        print(f"   账户状态: {account_info['canTrade']}")
        
        # 获取余额
        balances = [balance for balance in account_info['balances'] 
                   if float(balance['free']) > 0 or float(balance['locked']) > 0]
        
        print("   账户余额:")
        for balance in balances:
            print(f"     {balance['asset']}: 可用={balance['free']}, 锁定={balance['locked']}")
        
        return True
        
    except BinanceAPIException as e:
        print(f"❌ API连接失败: {e}")
        return False
    except Exception as e:
        print(f"❌ 连接测试异常: {e}")
        return False

if __name__ == "__main__":
    test_binance_connection()
