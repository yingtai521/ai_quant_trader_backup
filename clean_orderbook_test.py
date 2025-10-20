
class OrderBookScoringSystem:
    def __init__(self, exchange):
        self.exchange = exchange
    
    def get_overall_score(self, symbol, symbol_data):
        try:
            order_book = self.exchange.fetch_order_book(symbol, 20)
            return 0.8  # 模拟高分
        except:
            return 0.5

# 测试
class MockExchange:
    def fetch_order_book(self, symbol, limit):
        return {
            'bids': [[50000, 1.5], [49999, 2.0]],
            'asks': [[50001, 1.2], [50002, 1.8]]
        }

exchange = MockExchange()
scoring = OrderBookScoringSystem(exchange)
result = scoring.get_overall_score("BTCUSDT", {})
print(f"✅ 盘口评分: {result}")
