
"""
优化进度实时监控
"""

import time
import psutil
import os

def monitor_optimization():
    """监控优化进度"""
    print("📊 优化进度实时监控")
    print("=" * 50)
    
    start_time = time.time()
    check_count = 0
    
    while True:
        check_count += 1
        current_time = time.time()
        elapsed = current_time - start_time
        
        # 查找优化器进程
        optimizer_running = False
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                if proc.info['cmdline'] and any('strategy_optimizer' in arg for arg in proc.info['cmdline']):
                    optimizer_running = True
                    break
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        if optimizer_running:
            print(f"🔄 检查 {check_count} - 优化器运行中 - 已运行 {elapsed:.0f} 秒")
        else:
            print(f"✅ 优化器已完成 - 总用时: {elapsed:.0f} 秒")
            break
        
        time.sleep(10)  # 每10秒检查一次

if __name__ == "__main__":
    monitor_optimization()
