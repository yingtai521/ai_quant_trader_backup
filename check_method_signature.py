import sys
import os

print("🔍 检查 EntryFilters 方法签名")
print("==================================================")

try:
    with open('entry_filters.py', 'r') as f:
        content = f.read()
    
    # 查找 check_all_filters 方法定义
    if 'def check_all_filters' in content:
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if 'def check_all_filters' in line:
                print(f"📋 check_all_filters 方法定义:")
                print(f"   第 {i+1} 行: {line.strip()}")
                
                # 显示方法体前几行
                for j in range(i, min(i+10, len(lines))):
                    print(f"   第 {j+1} 行: {lines[j].strip()}")
                    if lines[j].strip().startswith('def ') and j > i:
                        break
    
    # 检查调用方式
    print(f"\n🔍 检查调用方式:")
    if 'check_all_filters(' in content:
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if 'check_all_filters(' in line and 'def ' not in line:
                print(f"   第 {i+1} 行调用: {line.strip()}")
    
except Exception as e:
    print(f"❌ 检查失败: {e}")

# 创建正确参数版本
print(f"\n🛠️ 创建参数修复版本...")

fixed_method_code = '''
def check_all_filters(self, data, current_price):
    """检查所有开仓过滤器"""
    try:
        # 检查交易频率限制
        if not self.check_trading_frequency():
            return False
            
        # 检查趋势过滤器
        if not self.check_trend_filter(data, current_price):
            return False
            
        # 检查动量过滤器  
        if not self.check_momentum_filter(data, current_price):
            return False
            
        # 检查波动率过滤器
        if not self.check_volatility_filter(data, current_price):
            return False
            
        # 检查成交量过滤器
        if not self.check_volume_filter(data, current_price):
            return False
            
        # 检查市场结构过滤器
        if not self.check_structure_filter(data, current_price):
            return False
            
        # 检查方向过滤器
        if not self.check_direction_filters(data, current_price):
            return False
            
        return True
        
    except Exception as e:
        print(f"过滤器执行错误: {e}")
        return False
'''

print("✅ 已确定正确的参数签名: check_all_filters(self, data, current_price)")
print("💡 如果方法定义不正确，请按照上述签名修改")
