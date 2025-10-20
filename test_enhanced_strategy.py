import sys
sys.path.append('.')

try:
    from fixed_multi_coin_strategy_enhanced import *
    print("✅ 增强策略导入成功!")
    
    # 测试盘口评分系统
    class MockExchange:
        def fetch_order_book(self, symbol, limit):
            return {
                'bids': [[50000, 1.5], [49999, 2.0], [49998, 1.0]],
                'asks': [[50001, 1.2], [50002, 1.8], [50003, 0.9]]
            }
    
    exchange = MockExchange()
    scoring_system = OrderBookScoringSystem(exchange)
    
    test_data = {
        'current_price': 50000,
        'volatility': 0.03,
        'trend_strength': 0.002
    }
    
    result = scoring_system.get_overall_score("BTCUSDT", test_data)
    print(f"📊 盘口评分测试结果: {result}")
    
    print("🎉 增强策略测试通过!")
    
except Exception as e:
    print(f"❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()
