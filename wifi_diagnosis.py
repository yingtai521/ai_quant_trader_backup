#!/usr/bin/env python3
"""
Wi-Fi网络诊断工具
"""

import subprocess
import re
import time

def check_wifi_signal():
    print("📡 Wi-Fi信号强度诊断")
    print("=" * 40)
    
    try:
        # 获取Wi-Fi信号信息（Mac命令）
        result = subprocess.run([
            "/System/Library/PrivateFrameworks/Apple80211.framework/Versions/Current/Resources/airport", 
            "-I"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            output = result.stdout
            
            # 提取信号强度
            rssi_match = re.search(r'agrCtlRSSI:\s*(-?\d+)', output)
            noise_match = re.search(r'agrCtlNoise:\s*(-?\d+)', output)
            ssid_match = re.search(r'SSID:\s*(.+)', output)
            
            if ssid_match:
                print(f"📶 连接网络: {ssid_match.group(1)}")
            
            if rssi_match and noise_match:
                rssi = int(rssi_match.group(1))
                noise = int(noise_match.group(1))
                snr = rssi - noise  # 信噪比
                
                print(f"📊 信号强度 (RSSI): {rssi} dBm")
                print(f"🔇 噪声水平: {noise} dBm")
                print(f"📈 信噪比 (SNR): {snr} dB")
                
                # 信号质量评估
                if rssi >= -50:
                    print("✅ 信号强度: 优秀")
                elif rssi >= -60:
                    print("✅ 信号强度: 良好")
                elif rssi >= -70:
                    print("⚠️  信号强度: 一般")
                else:
                    print("❌ 信号强度: 较差")
                
                if snr >= 25:
                    print("✅ 信噪比: 优秀")
                elif snr >= 20:
                    print("✅ 信噪比: 良好")
                elif snr >= 15:
                    print("⚠️  信噪比: 一般")
                else:
                    print("❌ 信噪比: 较差")
        
        # 测试网络稳定性
        print(f"\n🔄 网络稳定性测试...")
        ping_results = []
        for i in range(5):
            try:
                ping = subprocess.run(
                    ["ping", "-c", "1", "-W", "1000", "8.8.8.8"],
                    capture_output=True, text=True, timeout=2
                )
                if ping.returncode == 0:
                    time_match = re.search(r'time=(\d+\.?\d*)', ping.stdout)
                    if time_match:
                        ping_time = float(time_match.group(1))
                        ping_results.append(ping_time)
                        print(f"  Ping {i+1}: {ping_time}ms")
                else:
                    print(f"  Ping {i+1}: 超时")
                    ping_results.append(999)
            except:
                print(f"  Ping {i+1}: 失败")
                ping_results.append(999)
        
        if ping_results:
            avg_ping = sum(ping_results) / len(ping_results)
            packet_loss = ping_results.count(999) / len(ping_results) * 100
            
            print(f"\n📊 网络稳定性:")
            print(f"  平均延迟: {avg_ping:.1f}ms")
            print(f"  丢包率: {packet_loss:.1f}%")
            
            if packet_loss > 10:
                print("❌ 网络稳定性: 较差 (高丢包率)")
            elif avg_ping > 100:
                print("⚠️  网络稳定性: 一般 (高延迟)")
            else:
                print("✅ 网络稳定性: 良好")
    
    except Exception as e:
        print(f"❌ Wi-Fi诊断失败: {e}")
        print("💡 请手动检查Wi-Fi信号强度")

def suggest_improvements():
    """提供Wi-Fi改善建议"""
    print(f"\n💡 Wi-Fi信号改善建议:")
    print("1. 📍 位置优化:")
    print("   • 将路由器放置在中心位置")
    print("   • 避免墙壁、金属物体阻挡")
    print("   • 远离微波炉、蓝牙设备等干扰源")
    
    print("2. 🔧 路由器设置:")
    print("   • 重启路由器")
    print("   • 更新路由器固件")
    print("   • 更换Wi-Fi信道（避免拥挤信道）")
    
    print("3. 📶 信号增强:")
    print("   • 使用Wi-Fi信号放大器")
    print("   • 升级到Wi-Fi 6路由器")
    print("   • 使用网状网络系统")
    
    print("4. 🔌 有线连接:")
    print("   • 使用以太网线直接连接")
    print("   • 使用电力线网络适配器")

def main():
    print("🚀 开始Wi-Fi网络诊断")
    print("=" * 50)
    
    check_wifi_signal()
    suggest_improvements()
    
    print(f"\n🎯 量化交易对网络的要求:")
    print("   • 稳定连接: API请求不能频繁超时")
    print("   • 低延迟: 实时数据获取需要快速响应")
    print("   • 高可靠性: 交易执行不能因网络中断失败")

if __name__ == "__main__":
    main()
