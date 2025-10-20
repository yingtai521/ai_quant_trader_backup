#!/usr/bin/env python3
print("🧪 重新创建测试文件...")

class MockExchange:
    def fetch_order_book(self, symbol, limit):
        return {
            'bids': [[50000, 1.0], [49900, 2.0]],
            'asks': [[50100, 1.0], [50200, 2.0]]
        }

try:
    from fixed_enhanced_strategy import OrderBookFilter
    
    exchange = MockExchange()
    filter = OrderBookFilter(exchange)
    result = filter.check_order_book("BTCUSDT")
    print(f"✅ 测试结果: {result}")
    print("🎉 测试通过!")
    
except Exception as e:
    print(f"❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()
