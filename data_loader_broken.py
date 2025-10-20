import ccxt
import pandas as pd
import time
from config import TRADING_CONFIG
from config_secret import OKX_CONFIG

class DataLoader:
    def __init__(self, safe_mode=True):
        self.safe_mode = safe_mode(self):
        self.exchange = ccxt.okx({
            'apiKey': OKX_CONFIG['api_key'],
            'secret': OKX_CONFIG['secret'],
            'password': OKX_CONFIG['password'],
            'sandbox': OKX_CONFIG['testnet'],
        })
        self.symbol = TRADING_CONFIG['symbol']
        self.timeframe = TRADING_CONFIG['timeframe']
    
    def get_ohlcv_data(self, limit=100):
        """获取K线数据"""
        try:
            ohlcv = self.exchange.fetch_ohlcv(self.symbol, self.timeframe, limit=limit)
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            return df
        except Exception as e:
            print(f"获取数据失败: {e}")
            return None
    
    def get_current_price(self):
        """获取当前价格"""
        try:
            ticker = self.exchange.fetch_ticker(self.symbol)
            return ticker['last']
        except Exception as e:
            print(f"获取价格失败: {e}")
            return None