import time
import schedule
import logging
from datetime import datetime
from data_loader import DataLoader
from trade_engine import TradeEngine
from exchange_api import ExchangeAPI
from ai_strategy import AIStrategy

class LiveTrading:
    def __init__(self, test_mode=True):
        self.test_mode = test_mode
        self.is_running = False
        self.data_loader = DataLoader()
        self.exchange_api = ExchangeAPI()
        self.trade_engine = TradeEngine(self.data_loader, self.exchange_api)
        self.ai_strategy = AIStrategy(self.trade_engine)
        self.trade_engine.ai_strategy = self.ai_strategy  # 设置反向引用
        
        self.setup_logging()
        self.setup_schedule()
    
    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('live_trading.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def setup_schedule(self):
        """设置定时任务"""
        # 每5分钟执行一次主循环
        schedule.every(5).minutes.do(self.trading_cycle)
        
        # 每小时检查一次系统状态
        schedule.every(1).hours.do(self.system_check)
        
        # 每天报告一次
        schedule.every().day.at("08:00").do(self.daily_report)
    
    def start(self):
        """启动交易系统"""
        self.logger.info("🚀 启动AI量化交易系统...")
        
        # 测试连接
        if not self.exchange_api.test_connection():
            self.logger.error("❌ 交易所连接测试失败，系统停止")
            return False
        
        self.is_running = True
        
        # 加载AI模型
        self.load_ai_model()
        
        # 主循环
        try:
            while self.is_running:
                schedule.run_pending()
                time.sleep(1)
        except KeyboardInterrupt:
            self.logger.info("⏹️ 用户手动停止系统")
        except Exception as e:
            self.logger.error(f"❌ 系统异常: {e}")
        finally:
            self.stop()
        
        return True
    
    def stop(self):
        """停止交易系统"""
        self.logger.info("🛑 停止交易系统...")
        self.is_running = False
        
        # 关闭所有持仓（可选）
        if not self.test_mode:
            self.close_all_positions()
    
    def trading_cycle(self):
        """交易周期"""
        try:
            self.logger.info("--- 开始交易周期 ---")
            
            # 获取市场数据
            current_data = self.data_loader.get_ohlcv_data(limit=50)
            current_price = self.data_loader.get_current_price()
            
            if current_data is None or current_price is None:
                self.logger.error("❌ 获取市场数据失败")
                return
            
            # 更新AI模型
            if not self.ai_strategy.model_loaded:
                self.ai_strategy.train_model(current_data)
            
            # 检查现有持仓
            self.check_existing_positions(current_price, current_data)
            
            # 寻找新开仓机会
            self.find_new_opportunities(current_data, current_price)
            
            # 风险检查
            self.risk_management()
            
            self.logger.info("--- 交易周期结束 ---")
            
        except Exception as e:
            self.logger.error(f"交易周期异常: {e}")
    
    def check_existing_positions(self, current_price, current_data):
        """检查现有持仓"""
        for symbol, position in list(self.trade_engine.positions.items()):
            # 检查移动止盈
            if self.trade_engine.check_take_profit(current_price, position):
                self.trade_engine.close_position(symbol, "移动止盈平仓")
                continue
            
            # 检查止损
            if self.trade_engine.check_stop_loss(current_price, position):
                self.trade_engine.close_position(symbol, "止损平仓")
                continue
            
            # 检查横盘退出
            if self.ai_strategy.check_sideways_exit(position, datetime.now(), current_price):
                self.trade_engine.close_position(symbol, "横盘退出")
                continue
            
            # 检查加仓条件
            if self.trade_engine.should_add_position(current_price, position):
                if self.ai_strategy.should_add_position(current_data, position):
                    self.trade_engine.add_to_position(symbol, current_price)
    
    def find_new_opportunities(self, current_data, current_price):
        """寻找新开仓机会"""
        if len(self.trade_engine.positions) >= 3:
            return
        
        # 使用智能开仓过滤器
        direction, strength, reason = self.ai_strategy.should_open_position(current_data, current_price)
        
        if direction:
            self.logger.info(f"🎯 {direction.upper()}开仓信号: {reason}")
            
            # 执行开仓
            success = self.trade_engine.open_position('BTC-USDT-SWAP', direction, current_price)
            if success:
                self.logger.info(f"✅ {direction.upper()}开仓成功")
            else:
                self.logger.error(f"❌ {direction.upper()}开仓失败")
        else:
            # 记录详细报告
            report = self.ai_strategy.get_detailed_report(current_data)
            status_msg = f"⏸️ {reason} | 今日:{report['daily_trades']}次"
            if hasattr(self, 'last_status') and self.last_status != status_msg:
                self.logger.info(status_msg)
                self.last_status = status_msg
    
    def risk_management(self):
        """风险管理"""
        # 检查每日止损
        if self.trade_engine.daily_pnl <= -self.trade_engine.daily_stop_loss_percent:
            self.logger.error(f"🛑 触发每日止损，当日亏损: {self.trade_engine.daily_pnl:.2f} USDT")
            self.stop()
    
    def load_ai_model(self):
        """加载AI模型"""
        try:
            data = self.data_loader.get_ohlcv_data(limit=1000)
            if data is not None:
                self.ai_strategy.train_model(data)
                self.logger.info("🤖 AI模型加载完成")
            else:
                self.logger.warning("⚠️ 无法获取训练数据，AI功能受限")
        except Exception as e:
            self.logger.error(f"AI模型加载失败: {e}")
    
    def close_all_positions(self):
        """关闭所有持仓"""
        self.logger.info("🔒 关闭所有持仓...")
        for symbol in list(self.trade_engine.positions.keys()):
            self.trade_engine.close_position(symbol, "系统关闭")
    
    def system_check(self):
        """系统状态检查"""
        balance = self.exchange_api.get_balance()
        position_count = len(self.trade_engine.positions)
        
        self.logger.info(f"📈 系统状态 | 余额: {balance:.2f} USDT | 持仓: {position_count}")
    
    def daily_report(self):
        """每日报告"""
        balance = self.exchange_api.get_balance()
        daily_pnl = self.trade_engine.daily_pnl
        
        self.logger.info(f"📊 每日报告 | 余额: {balance:.2f} USDT | 当日盈亏: {daily_pnl:.2f} USDT")
        
        # 重置当日盈亏
        self.trade_engine.daily_pnl = 0