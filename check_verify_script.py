# 检查验证脚本中的保证金计算逻辑
print("🔍 分析验证脚本中的保证金计算")

# 从验证脚本中提取的关键计算步骤
initial_balance = 10000
first_position_ratio = 0.005
leverage = 100
base_price = 50000

first_margin = initial_balance * first_position_ratio  # 50 USDT
first_quantity = (first_margin * leverage) / base_price  # 0.1 BTC

print(f"初始计算:")
print(f"  首单保证金: ${first_margin:.2f}")
print(f"  首单数量: {first_quantity:.4f} BTC")

# 模拟第一次加仓
current_price = 50100  # 上涨0.2%
current_profit = (current_price - base_price) * first_quantity  # 盈利计算
add_margin = current_profit * 0.8  # 加仓保证金

print(f"\n第一次加仓计算:")
print(f"  价格: ${current_price}")
print(f"  盈利: (${current_price} - ${base_price}) × {first_quantity:.4f} = ${current_profit:.2f}")
print(f"  加仓保证金: ${current_profit:.2f} × 0.8 = ${add_margin:.2f}")

# 检查问题：是否重复应用了杠杆？
print(f"\n⚠️ 问题诊断:")
print(f"  正确的加仓数量计算: (${add_margin:.2f} × {leverage}) / ${current_price} = {(add_margin * leverage) / current_price:.6f} BTC")
print(f"  错误可能: 在加仓保证金计算中重复应用了杠杆")

# 正确的最大保证金估算
print(f"\n📊 理论保证金范围:")
print(f"  初始保证金: ${first_margin:.2f}")
print(f"  10次加仓后最大保证金: ~$220")
print(f"  当前报告的保证金: $1175.15 ← ❌ 明显错误")
