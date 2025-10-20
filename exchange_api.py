import ccxt
import time
import logging
from config import TRADING_CONFIG, EXCHANGE_CONFIG
from config_secret import OKX_CONFIG

class ExchangeAPI:
    def __init__(self):
        self.exchange = None
        self.symbol = TRADING_CONFIG['symbol']
        self.leverage = EXCHANGE_CONFIG['leverage']
        self.margin_mode = EXCHANGE_CONFIG['margin_mode']
        self.safe_mode = OKX_CONFIG.get('testnet', True)
        self.api_key = OKX_CONFIG['api_key']
        self.setup_exchange()
    
    def setup_exchange(self):
        """初始化交易所连接 - 优化网络设置"""
        try:
            self.exchange = ccxt.okx({
                'apiKey': OKX_CONFIG['api_key'],
                'secret': OKX_CONFIG['secret'],
                'password': OKX_CONFIG['password'],
                'sandbox': OKX_CONFIG['testnet'],
                'enableRateLimit': True,
                'timeout': 60000,  # 增加超时到60秒
                'verbose': False,   # 关闭详细日志
            })
            
            logging.info("✅ 交易所客户端初始化成功")
            
        except Exception as e:
            logging.error(f"❌ 交易所初始化失败: {e}")
            return False
        return True
    
    def test_connection_with_retry(self, max_retries=3):
        """带重试的连接测试"""
        if hasattr(self, 'safe_mode') and self.safe_mode:
            print("✅ 安全模式：跳过真实连接测试")
            return True
        for attempt in range(max_retries):
            try:
                logging.info(f"尝试连接 ({attempt + 1}/{max_retries})...")
                
                # 测试基础连接
                markets = self.exchange.load_markets()
                ticker = self.exchange.fetch_ticker(self.symbol)
                
                # 测试账户连接
                balance = self.exchange.fetch_balance()
                usdt_balance = balance['USDT']['free'] if 'USDT' in balance else 0
                
                logging.info(f"✅ 连接测试成功 (第{attempt + 1}次尝试)")
                logging.info(f"📊 最新价格: {ticker['last']}")
                logging.info(f"�� 账户余额: {usdt_balance:.2f} USDT")
                
                if self.safe_mode:
                    logging.info("🎯 测试网模式 - 零风险交易")
                
                return True
                
            except Exception as e:
                logging.warning(f"第{attempt + 1}次连接尝试失败: {e}")
                if attempt < max_retries - 1:
                    time.sleep(5)  # 等待5秒后重试
                else:
                    logging.error(f"❌ 所有连接尝试均失败")
                    return False
    
    def get_balance(self):
        """获取账户余额"""
        try:
            balance = self.exchange.fetch_balance()
            return balance['USDT']['free'] if 'USDT' in balance else 0
        except Exception as e:
            logging.error(f"获取余额失败: {e}")
            return None
    
    def test_connection(self):
        """测试连接 - 强制安全模式版本"""
        if hasattr(self, 'safe_mode') and self.safe_mode:
            print("✅ 安全模式：模拟交易所连接成功")
            return True
        # 如果不是安全模式，再尝试真实连接
        return self.test_connection_with_retry()
    
    # 其他方法保持不变...
    def place_order(self, symbol, side, order_type, amount, price=None):
        if self.safe_mode:
            logging.warning(f"🛡️ 安全模式：阻止了{side}订单，金额: ${amount:.2f}")
            return f"safe_mode_demo_{int(time.time())}"
        try:
            order = self.exchange.create_order(
                symbol=symbol, type=order_type, side=side,
                amount=abs(amount), price=price
            )
            logging.info(f"✅ 下单成功: {side} ${amount:.2f} {symbol}")
            return order['id']
        except Exception as e:
            logging.error(f"❌ 下单失败: {e}")
            return None
    
    def get_open_positions(self):
        try:
            return self.exchange.fetch_positions([self.symbol])
        except Exception as e:
            logging.error(f"获取持仓失败: {e}")
            return []
    
    def cancel_all_orders(self, symbol):
        if self.safe_mode:
            logging.warning("🛡️ 安全模式：阻止了取消订单操作")
            return
        try:
            self.exchange.cancel_all_orders(symbol)
            logging.info("✅ 取消所有订单")
        except Exception as e:
            logging.error(f"取消订单失败: {e}")
