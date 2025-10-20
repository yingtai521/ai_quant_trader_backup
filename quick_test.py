import pandas as pd
import numpy as np
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def quick_test():
    """快速测试简单策略核心逻辑"""
    logger.info("🧪 快速测试简单有效策略核心逻辑")
    
    # 测试ATR计算
    high = [100, 102, 101, 103, 105]
    low = [98, 99, 100, 101, 102] 
    close = [99, 101, 100, 102, 104]
    
    # 计算TR
    tr_values = []
    for i in range(1, len(high)):
        tr1 = high[i] - low[i]
        tr2 = abs(high[i] - close[i-1])
        tr3 = abs(low[i] - close[i-1])
        tr = max(tr1, tr2, tr3)
        tr_values.append(tr)
        logger.info(f"TR{i}: {tr:.2f}")
    
    atr = np.mean(tr_values)
    logger.info(f"ATR: {atr:.2f}")
    
    # 测试止盈止损计算
    entry_price = 100
    take_profit = entry_price + (atr * 1.5)
    stop_loss = entry_price - (atr * 1.0)
    
    logger.info(f"入场价格: {entry_price:.2f}")
    logger.info(f"止盈价格: {take_profit:.2f} (+{(take_profit-entry_price):.2f})")
    logger.info(f"止损价格: {stop_loss:.2f} (-{(entry_price-stop_loss):.2f})")
    
    # 测试信号生成
    prices = [95, 96, 97, 98, 99, 100, 101, 102, 103, 104]
    short_ma = np.mean(prices[-5:])  # 最近5个价格
    long_ma = np.mean(prices[-10:])  # 最近10个价格
    
    logger.info(f"短期均线({len(prices[-5:])}期): {short_ma:.2f}")
    logger.info(f"长期均线({len(prices[-10:])}期): {long_ma:.2f}")
    
    if short_ma > long_ma:
        logger.info("�� 产生做多信号")
    elif short_ma < long_ma:
        logger.info("📉 产生做空信号")
    else:
        logger.info("➡️  无明确信号")
    
    logger.info("🎉 核心逻辑测试完成！")

if __name__ == "__main__":
    quick_test()
