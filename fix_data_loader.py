"""
修复 DataLoader 类，添加缺失的方法
"""

# 读取当前 data_loader.py 内容
with open('data_loader.py', 'r') as f:
    content = f.read()

# 检查是否已经包含 get_historical_data 方法
if 'def get_historical_data' not in content:
    # 在 DataLoader 类中添加方法
    import re
    
    # 找到类定义的结束位置（最后一个方法之后）
    class_pattern = r"class DataLoader:.*?(?=def \w+|$)"
    match = re.search(class_pattern, content, re.DOTALL)
    
    if match:
        # 在类定义末尾添加新方法
        class_end = match.end()
        
        new_method = '''
    def get_historical_data(self, symbol='BTC/USDT', timeframe='5m', limit=100):
        """
        获取历史K线数据
        Args:
            symbol: 交易对
            timeframe: 时间周期
            limit: 数据条数
        Returns:
            pandas.DataFrame: K线数据
        """
        try:
            print(f"📊 获取历史数据: {symbol} {timeframe} 最近{limit}条")
            
            # 这里应该调用交易所API获取真实数据
            # 暂时使用模拟数据用于测试
            import pandas as pd
            import numpy as np
            from datetime import datetime, timedelta
            
            # 生成模拟数据（在实际使用中应该替换为真实API调用）
            end_time = datetime.now()
            start_time = end_time - timedelta(days=30)
            
            dates = pd.date_range(start=start_time, end=end_time, periods=limit)
            
            # 生成合理的价格数据
            base_price = 50000  # 基准价格
            prices = []
            current_price = base_price
            
            for i in range(limit):
                # 模拟价格波动
                change_percent = np.random.normal(0, 0.02)  # 2%波动
                current_price = current_price * (1 + change_percent)
                
                open_price = current_price
                high_price = current_price * (1 + abs(np.random.normal(0, 0.01)))
                low_price = current_price * (1 - abs(np.random.normal(0, 0.01)))
                close_price = current_price
                volume = np.random.uniform(100, 1000)
                
                prices.append({
                    'timestamp': dates[i],
                    'open': open_price,
                    'high': high_price,
                    'low': low_price,
                    'close': close_price,
                    'volume': volume
                })
            
            df = pd.DataFrame(prices)
            df.set_index('timestamp', inplace=True)
            
            print(f"✅ 成功生成 {len(df)} 条K线数据")
            return df
            
        except Exception as e:
            print(f"❌ 数据获取失败: {e}")
            import traceback
            traceback.print_exc()
            return None
'''
        
        # 插入新方法
        new_content = content[:class_end] + new_method + content[class_end:]
        
        with open('data_loader.py', 'w') as f:
            f.write(new_content)
        
        print("✅ 已添加 get_historical_data 方法到 DataLoader 类")
    else:
        print("❌ 无法找到 DataLoader 类定义")
else:
    print("✅ get_historical_data 方法已存在")

print("修复完成！")
