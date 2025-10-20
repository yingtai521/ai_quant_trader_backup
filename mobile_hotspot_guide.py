#!/usr/bin/env python3
"""
手机热点连接解决方案 - 立即改善网络
"""

import subprocess
import time

def test_mobile_hotspot():
    """测试手机热点连接"""
    print("📱 手机热点解决方案")
    print("=" * 50)
    
    print("🔧 设置步骤:")
    print("1. 打开手机的热点功能")
    print("2. 在Mac上选择手机热点Wi-Fi")
    print("3. 输入密码连接")
    print("4. 运行下面的网络测试")
    
    input("\n按回车键开始测试手机热点连接...")
    
    print("\n🔄 测试手机热点网络质量...")
    
    # 测试延迟和稳定性
    ping_results = []
    for i in range(5):
        try:
            start_time = time.time()
            result = subprocess.run(
                ["ping", "-c", "1", "-W", "1000", "8.8.8.8"],
                capture_output=True, text=True, timeout=2
            )
            end_time = time.time()
            
            if result.returncode == 0:
                time_match = subprocess.run(
                    ["ping", "-c", "1", "8.8.8.8"],
                    capture_output=True, text=True
                )
                if "time=" in time_match.stdout:
                    ping_time = time_match.stdout.split("time=")[1].split(" ")[0]
                    ping_results.append(float(ping_time))
                    print(f"  Ping {i+1}: {ping_time}ms")
                else:
                    ping_results.append((end_time - start_time) * 1000)
            else:
                print(f"  Ping {i+1}: 超时")
                ping_results.append(999)
        except:
            print(f"  Ping {i+1}: 失败")
            ping_results.append(999)
    
    if ping_results:
        successful_pings = [p for p in ping_results if p < 999]
        if successful_pings:
            avg_ping = sum(successful_pings) / len(successful_pings)
            packet_loss = (ping_results.count(999) / len(ping_results)) * 100
            
            print(f"\n📊 手机热点网络质量:")
            print(f"  平均延迟: {avg_ping:.1f}ms")
            print(f"  丢包率: {packet_loss:.1f}%")
            
            if packet_loss < 5 and avg_ping < 100:
                print("✅ 手机热点网络质量: 优秀 - 适合量化交易")
                return True
            elif packet_loss < 10 and avg_ping < 200:
                print("⚠️  手机热点网络质量: 一般 - 可以用于回测")
                return True
            else:
                print("❌ 手机热点网络质量: 较差 - 需要改善")
                return False
    
    return False

def test_exchange_connectivity():
    """测试交易所连接"""
    print(f"\n🔗 测试交易所API连接...")
    
    exchanges = [
        ("Binance", "api.binance.com"),
        ("OKX", "www.okx.com"),
    ]
    
    for name, host in exchanges:
        try:
            result = subprocess.run(
                ["curl", "-I", "--connect-timeout", "5", f"https://{host}"],
                capture_output=True, text=True
            )
            
            if "HTTP" in result.stdout:
                print(f"  ✅ {name}: 可连接")
            else:
                print(f"  ❌ {name}: 连接失败")
                
        except Exception as e:
            print(f"  ❌ {name}: 错误 - {e}")

def main():
    print("🚀 手机热点网络解决方案")
    print("💡 这是改善网络的最快方法")
    
    if test_mobile_hotspot():
        print(f"\n🎉 手机热点网络可用!")
        print("💡 建议在交易时使用手机热点")
        
        # 测试交易所连接
        test_exchange_connectivity()
        
        print(f"\n📋 下一步:")
        print("1. 保持手机热点连接")
        print("2. 重新运行Binance真实数据回测")
        print("3. 如果连接成功，开始真实数据回测")
    else:
        print(f"\n❌ 手机热点网络质量也不理想")
        print("💡 建议:")
        print("  • 移动手机位置寻找更好信号")
        print("  • 重启手机")
        print("  • 联系运营商检查网络状况")

if __name__ == "__main__":
    main()
