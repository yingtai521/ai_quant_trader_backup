# 修复exchange_api.py的安全模式
with open('exchange_api.py', 'r') as f:
    content = f.read()

# 确保test_connection方法在安全模式下直接返回成功
new_content = content.replace(
    "def test_connection(self) -> bool:",
    """def test_connection(self) -> bool:
        if self.safe_mode:
            logging.info("🛡️ 安全模式：模拟交易所连接成功")
            return True"""
)

with open('exchange_api.py', 'w') as f:
    f.write(new_content)

print("✅ 已修复exchange_api.py的安全模式")
