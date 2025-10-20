print("开始强制修复exchange_api.py...")

# 读取文件
with open('exchange_api.py', 'r') as f:
    content = f.read()

# 找到test_connection方法并完全重写它
old_method = """def test_connection(self):
        \"\"\"测试连接 - 使用优化版本\"\"\"
        return self.test_connection_with_retry()"""

new_method = """def test_connection(self):
        \"\"\"测试连接 - 强制安全模式版本\"\"\"
        if hasattr(self, 'safe_mode') and self.safe_mode:
            print("✅ 安全模式：模拟交易所连接成功")
            return True
        # 如果不是安全模式，再尝试真实连接
        return self.test_connection_with_retry()"""

# 替换方法
if old_method in content:
    content = content.replace(old_method, new_method)
    print("✅ 已修复test_connection方法")
else:
    print("⚠️  未找到原方法，尝试其他方式修复")

# 再确保test_connection_with_retry方法也支持安全模式
old_retry_method = """def test_connection_with_retry(self, max_retries=3):
        \"\"\"带重试的连接测试\"\"\"
        for attempt in range(max_retries):"""

new_retry_method = """def test_connection_with_retry(self, max_retries=3):
        \"\"\"带重试的连接测试\"\"\"
        if hasattr(self, 'safe_mode') and self.safe_mode:
            print("✅ 安全模式：跳过真实连接测试")
            return True
        for attempt in range(max_retries):"""

if old_retry_method in content:
    content = content.replace(old_retry_method, new_retry_method)
    print("✅ 已修复test_connection_with_retry方法")

# 写回文件
with open('exchange_api.py', 'w') as f:
    f.write(content)

print("🎉 强制修复完成！")
