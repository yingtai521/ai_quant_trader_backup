"""
自动监控脚本 - 检测文件更改并自动更新状态
"""

import os
import time
from datetime import datetime
import hashlib

class AutoMonitor:
    def __init__(self):
        self.watched_files = [
            'fixed_multi_coin_strategy.py',
            'accurate_backtest.py', 
            'comprehensive_strategy_validation.py',
            'unified_strategy_config.py'
        ]
        self.file_hashes = {}
        self.monitor_interval = 30  # 30秒检查一次
    
    def get_file_hash(self, file_path):
        """获取文件哈希值"""
        if not os.path.exists(file_path):
            return None
        with open(file_path, 'rb') as f:
            return hashlib.md5(f.read()).hexdigest()
    
    def check_for_changes(self):
        """检查文件更改"""
        changes = []
        for file in self.watched_files:
            current_hash = self.get_file_hash(file)
            if file in self.file_hashes and self.file_hashes[file] != current_hash:
                changes.append(file)
            self.file_hashes[file] = current_hash
        return changes
    
    def auto_update_status(self):
        """自动更新状态"""
        print("🔄 检测到文件更改，自动更新项目状态...")
        os.system('python3 ultimate_solution.py')
    
    def start_monitoring(self):
        """开始监控"""
        print("👁️  开始自动监控文件更改...")
        print(f"监控文件: {', '.join(self.watched_files)}")
        print("按 Ctrl+C 停止监控")
        
        # 初始化哈希值
        for file in self.watched_files:
            self.file_hashes[file] = self.get_file_hash(file)
        
        try:
            while True:
                changes = self.check_for_changes()
                if changes:
                    print(f"📝 检测到更改: {', '.join(changes)}")
                    self.auto_update_status()
                time.sleep(self.monitor_interval)
        except KeyboardInterrupt:
            print("\n⏹️  监控已停止")

if __name__ == "__main__":
    monitor = AutoMonitor()
    monitor.start_monitoring()
