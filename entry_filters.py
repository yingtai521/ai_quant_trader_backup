import pandas as pd
import numpy as np
import talib
from datetime import datetime, timedelta
from config import TRADING_CONFIG, ENTRY_FILTERS_CONFIG

class EntryFilters:
    def __init__(self):
        self.symbol = TRADING_CONFIG['symbol']
        self.config = ENTRY_FILTERS_CONFIG
        self.last_trade_time = None
        self.daily_trade_count = 0
        self.last_trade_date = datetime.now().date()
        
    def check_all_filters(self, data):
        """综合开仓过滤器 - 返回方向和信号强度"""
        if len(data) < 100:
            return None, 0, "数据不足"
        
        # 检查交易频率限制
        freq_check, freq_reason = self.check_trading_frequency()
        if not freq_check:
            return None, 0, freq_reason
        
        # 分别检查多头和空头信号强度
        long_strength, long_details = self.get_signal_strength(data, 'long')
        short_strength, short_details = self.get_signal_strength(data, 'short')
        
        # 确定开仓方向
        min_strength = 0.5
        
        if long_strength >= min_strength and short_strength < long_strength - 0.1:
            direction = 'long'
            strength = long_strength
        elif short_strength >= min_strength and long_strength < short_strength - 0.1:
            direction = 'short'  
            strength = short_strength
        else:
            return None, 0, f"信号强度不足(多:{long_strength:.2f}, 空:{short_strength:.2f})"
        
        # 检查具体过滤器
        passed, reason = self.check_direction_filters(data, direction)
        if passed:
            self.record_trade_attempt()
            return direction, strength, f"{reason} (强度:{strength:.2f})"
        else:
            return None, 0, reason
    
    def check_trading_frequency(self):
        """检查交易频率限制"""
        now = datetime.now()
        
        # 检查每日交易次数
        if now.date() != self.last_trade_date:
            self.daily_trade_count = 0
            self.last_trade_date = now.date()
        
        max_daily = 10
        if self.daily_trade_count >= max_daily:
            return False, f"达到每日最大交易次数: {max_daily}"
        
        # 检查冷却期
        if self.last_trade_time:
            cooling_minutes = 5
            time_diff = (now - self.last_trade_time).total_seconds() / 60
            if time_diff < cooling_minutes:
                return False, f"冷却期中，剩余{int(cooling_minutes - time_diff)}分钟"
        
        return True, "频率检查通过"
    
    def record_trade_attempt(self):
        """记录交易尝试"""
        self.last_trade_time = datetime.now()
        self.daily_trade_count += 1
    
    def get_signal_strength(self, data, direction):
        """获取信号强度 (0-1)"""
        try:
            close_prices = data['close'].values
            high_prices = data['high'].values
            low_prices = data['low'].values
            volumes = data['volume'].values
            
            scores = []
            weights = []
            
            # 1. 趋势强度 (权重30%)
            trend_score = self.calculate_trend_strength(close_prices, direction)
            scores.append(trend_score)
            weights.append(0.3)
            
            # 2. 动量强度 (权重25%)
            momentum_score = self.calculate_momentum_strength(close_prices, direction)
            scores.append(momentum_score)
            weights.append(0.25)
            
            # 3. 成交量强度 (权重20%)
            volume_score = self.calculate_volume_strength(volumes)
            scores.append(volume_score)
            weights.append(0.2)
            
            # 4. 波动率适应性 (权重15%)
            volatility_score = self.calculate_volatility_strength(high_prices, low_prices, close_prices)
            scores.append(volatility_score)
            weights.append(0.15)
            
            # 5. 市场结构 (权重10%)
            structure_score = self.calculate_structure_strength(high_prices, low_prices, close_prices, direction)
            scores.append(structure_score)
            weights.append(0.1)
            
            # 计算加权得分
            total_score = sum(score * weight for score, weight in zip(scores, weights))
            
            details = {
                'trend': trend_score,
                'momentum': momentum_score,
                'volume': volume_score,
                'volatility': volatility_score,
                'structure': structure_score,
                'total': total_score
            }
            
            return total_score, details
            
        except Exception as e:
            print(f"信号强度计算错误: {e}")
            return 0, {}
    
    def calculate_trend_strength(self, close_prices, direction):
        """计算趋势强度"""
        try:
            ema_fast = talib.EMA(close_prices, timeperiod=self.config['trend_filter']['ema_fast'])
            ema_slow = talib.EMA(close_prices, timeperiod=self.config['trend_filter']['ema_slow'])
            
            if len(ema_fast) < 2 or len(ema_slow) < 2:
                return 0
            
            if direction == 'long':
                if ema_fast[-1] > ema_slow[-1]:
                    trend_ratio = (ema_fast[-1] - ema_slow[-1]) / ema_slow[-1]
                    min_strength = self.config['trend_filter']['min_trend_strength']
                    if trend_ratio >= min_strength:
                        return min(1.0, trend_ratio / 0.01)
                    else:
                        return trend_ratio / min_strength * 0.5
                return 0
            else:  # short
                if ema_fast[-1] < ema_slow[-1]:
                    trend_ratio = (ema_slow[-1] - ema_fast[-1]) / ema_fast[-1]
                    min_strength = self.config['trend_filter']['min_trend_strength']
                    if trend_ratio >= min_strength:
                        return min(1.0, trend_ratio / 0.01)
                    else:
                        return trend_ratio / min_strength * 0.5
                return 0
                
        except:
            return 0
    
    def calculate_momentum_strength(self, close_prices, direction):
        """计算动量强度"""
        try:
            rsi = talib.RSI(close_prices, timeperiod=self.config['momentum_filter']['rsi_period'])
            macd, macd_signal, _ = talib.MACD(close_prices,
                                            fastperiod=self.config['momentum_filter']['macd_fast'],
                                            slowperiod=self.config['momentum_filter']['macd_slow'],
                                            signalperiod=self.config['momentum_filter']['macd_signal'])
            
            if len(rsi) < 1 or len(macd) < 2:
                return 0
            
            current_rsi = rsi[-1]
            
            # RSI得分
            if direction == 'long':
                rsi_min = self.config['momentum_filter']['long_rsi_min']
                rsi_max = self.config['momentum_filter']['long_rsi_max']
                if rsi_min <= current_rsi <= rsi_max:
                    rsi_score = 1.0 - 2 * min(abs(current_rsi - rsi_min), abs(current_rsi - rsi_max)) / (rsi_max - rsi_min)
                else:
                    rsi_score = 0
            else:  # short
                rsi_min = self.config['momentum_filter']['short_rsi_min']
                rsi_max = self.config['momentum_filter']['short_rsi_max']
                if rsi_min <= current_rsi <= rsi_max:
                    rsi_score = 1.0 - 2 * min(abs(current_rsi - rsi_min), abs(current_rsi - rsi_max)) / (rsi_max - rsi_min)
                else:
                    rsi_score = 0
            
            # MACD得分
            if direction == 'long':
                macd_score = 1.0 if macd[-1] > macd_signal[-1] and macd[-1] > 0 else 0.3
            else:  # short
                macd_score = 1.0 if macd[-1] < macd_signal[-1] and macd[-1] < 0 else 0.3
            
            return (rsi_score + macd_score) / 2
            
        except:
            return 0
    
    def calculate_volume_strength(self, volumes):
        """计算成交量强度"""
        try:
            if len(volumes) < 20:
                return 0.5
            
            volume_ma = talib.SMA(volumes, timeperiod=self.config['volume_filter']['volume_ma_period'])
            if len(volume_ma) < 1:
                return 0.5
            
            current_volume = volumes[-1]
            volume_ratio = current_volume / volume_ma[-1]
            min_ratio = self.config['volume_filter']['min_volume_ratio']
            
            if volume_ratio >= min_ratio:
                return min(1.0, (volume_ratio - min_ratio) * 2 + 0.5)
            else:
                return volume_ratio / min_ratio * 0.5
                
        except:
            return 0.5
    
    def calculate_volatility_strength(self, high_prices, low_prices, close_prices):
        """计算波动率适应性强度"""
        try:
            atr = talib.ATR(high_prices, low_prices, close_prices,
                           timeperiod=self.config['volatility_filter']['atr_period'])
            if len(atr) < 1:
                return 0.5
            
            current_atr = atr[-1]
            current_price = close_prices[-1]
            atr_ratio = current_atr / current_price
            
            max_ratio = self.config['volatility_filter']['max_atr_ratio']
            min_ratio = self.config['volatility_filter']['min_atr_ratio']
            
            if min_ratio <= atr_ratio <= max_ratio:
                ideal_ratio = (min_ratio + max_ratio) / 2
                distance = abs(atr_ratio - ideal_ratio) / (max_ratio - min_ratio)
                return 1.0 - distance
            elif atr_ratio < min_ratio:
                return atr_ratio / min_ratio * 0.5
            else:
                return max(0, 1.0 - (atr_ratio - max_ratio) / max_ratio)
                
        except:
            return 0.5
    
    def calculate_structure_strength(self, high_prices, low_prices, close_prices, direction):
        """计算市场结构强度"""
        try:
            current_price = close_prices[-1]
            recent_high = np.max(high_prices[-20:])
            recent_low = np.min(low_prices[-20:])
            
            if direction == 'long':
                required_distance = self.config['structure_filter']['resistance_distance']
                actual_distance = (recent_high - current_price) / current_price
            else:  # short
                required_distance = self.config['structure_filter']['support_distance']
                actual_distance = (current_price - recent_low) / current_price
            
            if actual_distance >= required_distance:
                return 1.0
            else:
                return actual_distance / required_distance
                
        except:
            return 0.5
    
    def check_direction_filters(self, data, direction):
        """检查具体的方向过滤器"""
        try:
            close_prices = data['close'].values
            high_prices = data['high'].values
            low_prices = data['low'].values
            volumes = data['volume'].values
            
            filter_results = []
            
            # 1. 趋势过滤器检查
            trend_passed, trend_reason = self.check_trend_filter(close_prices, direction)
            filter_results.append((trend_passed, f"趋势: {trend_reason}"))
            
            # 2. 动量过滤器检查
            momentum_passed, momentum_reason = self.check_momentum_filter(close_prices, direction)
            filter_results.append((momentum_passed, f"动量: {momentum_reason}"))
            
            # 3. 波动率过滤器检查
            volatility_passed, volatility_reason = self.check_volatility_filter(high_prices, low_prices, close_prices)
            filter_results.append((volatility_passed, f"波动率: {volatility_reason}"))
            
            # 4. 成交量过滤器检查
            volume_passed, volume_reason = self.check_volume_filter(volumes)
            filter_results.append((volume_passed, f"成交量: {volume_reason}"))
            
            # 5. 结构过滤器检查
            structure_passed, structure_reason = self.check_structure_filter(high_prices, low_prices, close_prices, direction)
            filter_results.append((structure_passed, f"结构: {structure_reason}"))
            
            # 汇总结果
            failed_filters = [reason for passed, reason in filter_results if not passed]
            if failed_filters:
                return False, " | ".join(failed_filters)
            else:
                return True, f"{direction}所有条件满足"
                
        except Exception as e:
            return False, f"过滤器检查异常: {e}"
    
    def check_trend_filter(self, close_prices, direction):
        """检查趋势过滤器"""
        ema_fast = talib.EMA(close_prices, timeperiod=self.config['trend_filter']['ema_fast'])
        ema_slow = talib.EMA(close_prices, timeperiod=self.config['trend_filter']['ema_slow'])
        
        if len(ema_fast) < 2 or len(ema_slow) < 2:
            return False, "指标计算失败"
        
        if direction == 'long':
            if ema_fast[-1] <= ema_slow[-1]:
                return False, "快线不在慢线之上"
            
            trend_strength = (ema_fast[-1] - ema_slow[-1]) / ema_slow[-1]
            if trend_strength < self.config['trend_filter']['min_trend_strength']:
                return False, f"趋势强度不足{trend_strength:.3%}"
            
            return True, "趋势向上"
        else:  # short
            if ema_fast[-1] >= ema_slow[-1]:
                return False, "快线不在慢线之下"
            
            trend_strength = (ema_slow[-1] - ema_fast[-1]) / ema_fast[-1]
            if trend_strength < self.config['trend_filter']['min_trend_strength']:
                return False, f"趋势强度不足{trend_strength:.3%}"
            
            return True, "趋势向下"
    
    def check_momentum_filter(self, close_prices, direction):
        """检查动量过滤器"""
        rsi = talib.RSI(close_prices, timeperiod=self.config['momentum_filter']['rsi_period'])
        if len(rsi) < 1:
            return False, "RSI计算失败"
        
        current_rsi = rsi[-1]
        
        if direction == 'long':
            rsi_min = self.config['momentum_filter']['long_rsi_min']
            rsi_max = self.config['momentum_filter']['long_rsi_max']
            if current_rsi < rsi_min:
                return False, f"RSI{current_rsi:.1f}低于{rsi_min}"
            if current_rsi > rsi_max:
                return False, f"RSI{current_rsi:.1f}高于{rsi_max}"
        else:  # short
            rsi_min = self.config['momentum_filter']['short_rsi_min']
            rsi_max = self.config['momentum_filter']['short_rsi_max']
            if current_rsi < rsi_min:
                return False, f"RSI{current_rsi:.1f}低于{rsi_min}"
            if current_rsi > rsi_max:
                return False, f"RSI{current_rsi:.1f}高于{rsi_max}"
        
        return True, f"RSI{current_rsi:.1f}在理想区间"
    
    def check_volatility_filter(self, high_prices, low_prices, close_prices):
        """检查波动率过滤器"""
        atr = talib.ATR(high_prices, low_prices, close_prices,
                       timeperiod=self.config['volatility_filter']['atr_period'])
        if len(atr) < 1:
            return False, "ATR计算失败"
        
        current_atr = atr[-1]
        current_price = close_prices[-1]
        atr_ratio = current_atr / current_price
        
        max_ratio = self.config['volatility_filter']['max_atr_ratio']
        min_ratio = self.config['volatility_filter']['min_atr_ratio']
        
        if atr_ratio > max_ratio:
            return False, f"波动率{atr_ratio:.3%}过高"
        if atr_ratio < min_ratio:
            return False, f"波动率{atr_ratio:.3%}过低"
        
        return True, f"波动率{atr_ratio:.3%}合适"
    
    def check_volume_filter(self, volumes):
        """检查成交量过滤器"""
        if len(volumes) < 20:
            return False, "成交量数据不足"
        
        volume_ma = talib.SMA(volumes, timeperiod=self.config['volume_filter']['volume_ma_period'])
        if len(volume_ma) < 1:
            return False, "成交量均线计算失败"
        
        current_volume = volumes[-1]
        volume_ratio = current_volume / volume_ma[-1]
        min_ratio = self.config['volume_filter']['min_volume_ratio']
        
        if volume_ratio < min_ratio:
            return False, f"成交量{volume_ratio:.2f}x不足"
        
        return True, f"成交量{volume_ratio:.2f}x充足"
    
    def check_structure_filter(self, high_prices, low_prices, close_prices, direction):
        """检查市场结构过滤器"""
        current_price = close_prices[-1]
        recent_high = np.max(high_prices[-20:])
        recent_low = np.min(low_prices[-20:])
        
        if direction == 'long':
            distance_to_resistance = (recent_high - current_price) / current_price
            required_distance = self.config['structure_filter']['resistance_distance']
            if distance_to_resistance < required_distance:
                return False, f"距阻力位{distance_to_resistance:.2%}过近"
        else:  # short
            distance_to_support = (current_price - recent_low) / current_price
            required_distance = self.config['structure_filter']['support_distance']
            if distance_to_support < required_distance:
                return False, f"距支撑位{distance_to_support:.2%}过近"
        
        return True, "市场结构良好"
    
    def get_detailed_report(self, data):
        """获取详细的信号报告"""
        long_strength, long_details = self.get_signal_strength(data, 'long')
        short_strength, short_details = self.get_signal_strength(data, 'short')
        
        report = {
            'long_strength': long_strength,
            'short_strength': short_strength,
            'long_details': long_details,
            'short_details': short_details,
            'daily_trades': self.daily_trade_count,
            'recommendation': '等待'
        }
        
        min_strength = 0.5
        
        if long_strength >= min_strength and short_strength < long_strength - 0.1:
            report['recommendation'] = f'做多 (强度: {long_strength:.2f})'
        elif short_strength >= min_strength and long_strength < short_strength - 0.1:
            report['recommendation'] = f'做空 (强度: {short_strength:.2f})'
        elif long_strength >= min_strength and short_strength >= min_strength:
            report['recommendation'] = '多空冲突，观望'
        else:
            report['recommendation'] = f'信号不足(多:{long_strength:.2f}, 空:{short_strength:.2f})'
            
        return report