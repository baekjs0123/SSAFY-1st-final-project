import json
import logging
from typing import Dict, List, Optional, Any
from decimal import Decimal
from datetime import datetime, timedelta
from openai import OpenAI
from django.conf import settings
from .models import StockSymbol, StockCandle, StockQuote

logger = logging.getLogger(__name__)


class StockAnalysisService:
    """OpenAI를 활용한 주식 분석 서비스"""
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        
    def prepare_stock_data(self, symbol: str, days: int = 30) -> Dict[str, Any]:
        """분석용 주식 데이터 준비"""
        try:
            stock_symbol = StockSymbol.objects.get(symbol=symbol)
            
            # 최신 시세
            latest_quote = stock_symbol.quotes.order_by('-retrieved_at').first()
            
            # 캔들 데이터 (최근 30일)
            candles = stock_symbol.candles.filter(
                resolution='D'
            ).order_by('-timestamp')[:days]
            
            if not latest_quote or not candles.exists():
                raise ValueError(f"Insufficient data for {symbol}")
            
            # 가격 데이터 추출
            prices = []
            volumes = []
            for candle in reversed(candles):  # 시간순 정렬
                prices.append({
                    'date': datetime.fromtimestamp(candle.timestamp).strftime('%Y-%m-%d'),
                    'open': float(candle.open_price),
                    'high': float(candle.high_price),
                    'low': float(candle.low_price),
                    'close': float(candle.close_price),
                    'volume': candle.volume
                })
                volumes.append(candle.volume)
            
            # 기술적 지표 계산
            technical_indicators = self._calculate_technical_indicators(prices)
            
            return {
                'symbol': symbol,
                'description': stock_symbol.description,
                'exchange': stock_symbol.exchange,
                'currency': stock_symbol.currency,
                'current_price': float(latest_quote.current_price),
                'change': float(latest_quote.change),
                'percent_change': float(latest_quote.percent_change),
                'volume': latest_quote.volume,
                'prices': prices,
                'technical_indicators': technical_indicators,
                'data_period_days': len(prices)
            }
            
        except Exception as e:
            logger.error(f"Error preparing stock data for {symbol}: {e}")
            raise
    
    def _calculate_technical_indicators(self, prices: List[Dict]) -> Dict[str, Any]:
        """기술적 지표 계산"""
        if len(prices) < 20:
            return {}
        
        closes = [p['close'] for p in prices]
        volumes = [p['volume'] for p in prices]
        
        # 이동평균
        sma_5 = sum(closes[-5:]) / 5 if len(closes) >= 5 else None
        sma_10 = sum(closes[-10:]) / 10 if len(closes) >= 10 else None
        sma_20 = sum(closes[-20:]) / 20 if len(closes) >= 20 else None
        
        # 변동성 (표준편차)
        if len(closes) >= 20:
            avg_20 = sum(closes[-20:]) / 20
            variance = sum((p - avg_20) ** 2 for p in closes[-20:]) / 20
            volatility = variance ** 0.5
        else:
            volatility = None
        
        # RSI (14일)
        rsi = self._calculate_rsi(closes) if len(closes) >= 15 else None
        
        # 거래량 평균
        avg_volume = sum(volumes[-10:]) / 10 if len(volumes) >= 10 else None
        
        return {
            'sma_5': sma_5,
            'sma_10': sma_10,
            'sma_20': sma_20,
            'volatility': volatility,
            'rsi': rsi,
            'avg_volume': avg_volume,
            'price_trend': self._analyze_trend(closes[-10:]) if len(closes) >= 10 else None
        }
    
    def _calculate_rsi(self, prices: List[float], period: int = 14) -> Optional[float]:
        """RSI 계산"""
        if len(prices) < period + 1:
            return None
        
        gains = []
        losses = []
        
        for i in range(1, len(prices)):
            change = prices[i] - prices[i-1]
            if change > 0:
                gains.append(change)
                losses.append(0)
            else:
                gains.append(0)
                losses.append(abs(change))
        
        if len(gains) < period:
            return None
        
        avg_gain = sum(gains[-period:]) / period
        avg_loss = sum(losses[-period:]) / period
        
        if avg_loss == 0:
            return 100
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return round(rsi, 2)
    
    def _analyze_trend(self, prices: List[float]) -> str:
        """추세 분석"""
        if len(prices) < 3:
            return 'neutral'
        
        recent_avg = sum(prices[-3:]) / 3
        earlier_avg = sum(prices[:3]) / 3
        
        change_percent = ((recent_avg - earlier_avg) / earlier_avg) * 100
        
        if change_percent > 5:
            return 'strong_uptrend'
        elif change_percent > 2:
            return 'uptrend'
        elif change_percent < -5:
            return 'strong_downtrend'
        elif change_percent < -2:
            return 'downtrend'
        else:
            return 'neutral'
    
    def generate_recommendation(self, symbol: str, user_profile: Dict[str, Any]) -> Dict[str, Any]:
        """OpenAI를 사용한 매수/매도 추천 생성"""
        try:
            # 주식 데이터 준비
            stock_data = self.prepare_stock_data(symbol)
            
            # OpenAI 프롬프트 구성
            prompt = self._build_analysis_prompt(stock_data, user_profile)
            
            # OpenAI API 호출
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": """
                        당신은 전문 금융 분석가입니다. 주어진 주식 데이터와 사용자 프로필을 바탕으로 
                        매수가와 매도가를 추천해주세요. 
                        
                        응답은 반드시 다음 JSON 형식으로만 제공하세요:
                        {
                            "buy_price": 숫자,
                            "sell_price": 숫자,
                            "confidence_score": 0.0~1.0 사이 숫자,
                            "reasoning": "추천 근거 설명",
                            "risk_level": "low|medium|high",
                            "holding_period": "short|medium|long"
                        }
                        """
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                max_tokens=1000
            )
            
            # 응답 파싱
            content = response.choices[0].message.content.strip()
            
            # JSON 추출 (```json으로 둘러싸인 경우 처리)
            if '```json' in content:
                start = content.find('```json') + 7
                end = content.find('```', start)
                content = content[start:end]
            elif '```' in content:
                start = content.find('```') + 3
                end = content.find('```', start)
                content = content[start:end]
            
            try:
                recommendation = json.loads(content)
            except json.JSONDecodeError:
                # JSON 파싱 실패 시 기본값 반환
                logger.warning(f"Failed to parse OpenAI response: {content}")
                recommendation = self._generate_fallback_recommendation(stock_data)
            
            # 데이터 검증 및 보정
            current_price = stock_data['current_price']
            
            if 'buy_price' not in recommendation:
                recommendation['buy_price'] = current_price * 0.95
            if 'sell_price' not in recommendation:
                recommendation['sell_price'] = current_price * 1.1
            if 'confidence_score' not in recommendation:
                recommendation['confidence_score'] = 0.5
            
            # 가격 범위 검증 (현재가의 ±30% 범위)
            min_price = current_price * 0.7
            max_price = current_price * 1.3
            
            recommendation['buy_price'] = max(min_price, min(max_price, recommendation['buy_price']))
            recommendation['sell_price'] = max(min_price, min(max_price, recommendation['sell_price']))
            
            # 추가 메타데이터
            recommendation['analysis_timestamp'] = datetime.now().isoformat()
            recommendation['current_price'] = current_price
            recommendation['stock_data_summary'] = {
                'symbol': symbol,
                'change_percent': stock_data['percent_change'],
                'volatility': stock_data['technical_indicators'].get('volatility'),
                'rsi': stock_data['technical_indicators'].get('rsi'),
                'trend': stock_data['technical_indicators'].get('price_trend')
            }
            
            logger.info(f"Generated recommendation for {symbol}: buy={recommendation['buy_price']}, sell={recommendation['sell_price']}")
            return recommendation
            
        except Exception as e:
            logger.error(f"Error generating recommendation for {symbol}: {e}")
            # 오류 발생 시 기본 추천 반환
            stock_data = self.prepare_stock_data(symbol)
            return self._generate_fallback_recommendation(stock_data)
    
    def _build_analysis_prompt(self, stock_data: Dict[str, Any], user_profile: Dict[str, Any]) -> str:
        """분석용 프롬프트 구성"""
        prompt = f"""
주식 분석 요청:

== 주식 정보 ==
- 심볼: {stock_data['symbol']}
- 회사명: {stock_data['description']}
- 거래소: {stock_data['exchange']}
- 현재가: {stock_data['current_price']} {stock_data['currency']}
- 변동률: {stock_data['percent_change']}%
- 거래량: {stock_data['volume']:,}

== 기술적 지표 ==
"""
        
        if stock_data['technical_indicators']:
            indicators = stock_data['technical_indicators']
            if indicators.get('sma_5'):
                prompt += f"- 5일 이동평균: {indicators['sma_5']:.2f}\n"
            if indicators.get('sma_20'):
                prompt += f"- 20일 이동평균: {indicators['sma_20']:.2f}\n"
            if indicators.get('rsi'):
                prompt += f"- RSI: {indicators['rsi']}\n"
            if indicators.get('volatility'):
                prompt += f"- 변동성: {indicators['volatility']:.2f}\n"
            if indicators.get('price_trend'):
                prompt += f"- 추세: {indicators['price_trend']}\n"
        
        prompt += f"""
== 사용자 프로필 ==
- 나이: {user_profile.get('age', 'N/A')}
- 위험 성향: {user_profile.get('risk_tolerance', 'medium')}
- 투자 경험: {user_profile.get('experience_level', 'beginner')}
- 투자 기간: {user_profile.get('investment_horizon', 'medium')}
- 목표 수익률: {user_profile.get('target_return', 'N/A')}%

== 최근 {len(stock_data['prices'])}일 가격 데이터 ==
"""
        
        # 최근 5일 데이터만 포함
        recent_prices = stock_data['prices'][-5:]
        for price in recent_prices:
            prompt += f"- {price['date']}: 시가 {price['open']}, 고가 {price['high']}, 저가 {price['low']}, 종가 {price['close']}\n"
        
        prompt += """
위의 데이터를 바탕으로 적절한 매수가와 매도가를 추천해주세요. 
사용자의 위험 성향과 투자 기간을 고려하여 신중하게 분석해주세요.
"""
        
        return prompt
    
    def _generate_fallback_recommendation(self, stock_data: Dict[str, Any]) -> Dict[str, Any]:
        """기본 추천 생성 (AI 실패 시)"""
        current_price = stock_data['current_price']
        
        # 기술적 지표 기반 간단한 추천
        volatility = stock_data['technical_indicators'].get('volatility', current_price * 0.02)
        
        # 변동성이 높으면 더 보수적으로
        buy_discount = min(0.1, volatility / current_price + 0.02)  # 2~10%
        sell_premium = min(0.15, volatility / current_price + 0.05)  # 5~15%
        
        return {
            'buy_price': round(current_price * (1 - buy_discount), 2),
            'sell_price': round(current_price * (1 + sell_premium), 2),
            'confidence_score': 0.3,  # 낮은 신뢰도
            'reasoning': '기술적 분석 기반 기본 추천',
            'risk_level': 'medium',
            'holding_period': 'medium',
            'analysis_timestamp': datetime.now().isoformat(),
            'current_price': current_price,
            'is_fallback': True
        }
    
    def analyze_stock_with_market_data(self, symbol: str, market_data: Dict[str, Any], 
                                     risk_tolerance: str = 'medium', 
                                     investment_amount: int = 1000000) -> Dict[str, Any]:
        """금융위원회 API 데이터를 바탕으로 AI 분석 수행"""
        try:
            # 시장 데이터 기반 프롬프트 구성
            prompt = self._build_market_data_prompt(symbol, market_data, risk_tolerance, investment_amount)
            
            # OpenAI API 호출
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": """
                        당신은 전문 금융 분석가입니다. 주어진 한국 주식 시장 데이터와 기술적 분석 결과를 바탕으로 
                        투자 조언을 제공해주세요.
                        
                        응답은 반드시 다음 JSON 형식으로만 제공하세요:
                        {
                            "confidence": 0.0~1.0 사이 숫자,
                            "reasoning": "투자 근거 설명 (한국어)",
                            "market_context": "시장 상황 분석 (한국어)",
                            "risk_assessment": "위험 평가 (한국어)",
                            "recommendation": "BUY|SELL|HOLD",
                            "holding_period": "1-3개월|3-6개월|6개월 이상",
                            "key_factors": ["주요 고려사항1", "주요 고려사항2", "주요 고려사항3"]
                        }
                        """
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                max_tokens=1500
            )
            
            # 응답 파싱
            content = response.choices[0].message.content.strip()
            
            # JSON 추출
            if '```json' in content:
                start = content.find('```json') + 7
                end = content.find('```', start)
                content = content[start:end]
            elif '```' in content:
                start = content.find('```') + 3
                end = content.find('```', start)
                content = content[start:end]
            
            try:
                analysis = json.loads(content)
            except json.JSONDecodeError:
                logger.warning(f"Failed to parse OpenAI response for market analysis: {content}")
                analysis = self._generate_fallback_market_analysis(market_data)
            
            # 데이터 검증 및 보정
            if 'confidence' not in analysis:
                analysis['confidence'] = 0.6
            if 'reasoning' not in analysis:
                analysis['reasoning'] = '기술적 분석 기반 추천'
            if 'market_context' not in analysis:
                analysis['market_context'] = '일반적인 시장 상황'
            if 'recommendation' not in analysis:
                # 기술적 지표 기반 추천 결정
                current_price = market_data.get('current_price', 0)
                buy_price = market_data.get('buy_price', 0)
                sell_price = market_data.get('sell_price', 0)
                
                if current_price <= buy_price * 1.02:
                    analysis['recommendation'] = 'BUY'
                elif current_price >= sell_price * 0.98:
                    analysis['recommendation'] = 'SELL'
                else:
                    analysis['recommendation'] = 'HOLD'
            
            # 추가 메타데이터
            analysis['analysis_timestamp'] = datetime.now().isoformat()
            analysis['market_data_summary'] = {
                'current_price': market_data.get('current_price', 0),
                'buy_price': market_data.get('buy_price', 0),
                'sell_price': market_data.get('sell_price', 0),
                'volatility': market_data.get('volatility', 0),
                'ma5': market_data.get('ma5', 0),
                'ma20': market_data.get('ma20', 0)
            }
            
            logger.info(f"Generated market analysis for {symbol}: {analysis['recommendation']}")
            return analysis
            
        except Exception as e:
            logger.error(f"Error in market data analysis for {symbol}: {e}")
            return self._generate_fallback_market_analysis(market_data)
    
    def _build_market_data_prompt(self, symbol: str, market_data: Dict[str, Any], 
                                risk_tolerance: str, investment_amount: int) -> str:
        """시장 데이터 기반 프롬프트 구성"""
        prompt = f"""
한국 주식 시장 분석 요청:

== 종목 정보 ==
- 종목 코드: {symbol}
- 종목명: {market_data.get('stock_name', 'N/A')}
- 시장: {market_data.get('market', 'KOSPI')}
- 기준일: {market_data.get('base_date', 'N/A')}

== 현재 시세 및 기술적 분석 ==
- 현재가: {market_data.get('current_price', 0):,.0f}원
- 추천 매수가: {market_data.get('buy_price', 0):,.0f}원
- 추천 매도가: {market_data.get('sell_price', 0):,.0f}원
- 지지선: {market_data.get('support_level', 0):,.0f}원
- 저항선: {market_data.get('resistance_level', 0):,.0f}원
- 5일 이동평균: {market_data.get('ma5', 0):,.0f}원
- 20일 이동평균: {market_data.get('ma20', 0):,.0f}원
- 변동성: {market_data.get('volatility', 0):.1f}%

== 시장 분석 ==
{market_data.get('analysis', '기술적 분석 결과 없음')}

== 거래 정보 ==
- 거래량: {market_data.get('trading_volume', 'N/A')}주
- 거래대금: {market_data.get('trading_value', 'N/A')}원
- 시가총액: {market_data.get('market_cap', 'N/A')}원

== 투자자 프로필 ==
- 위험 성향: {risk_tolerance}
- 투자 금액: {investment_amount:,}원

위의 정보를 바탕으로 이 종목에 대한 종합적인 투자 분석을 제공해주세요.
한국 주식 시장의 특성과 현재 경제 상황을 고려하여 신중하게 분석해주세요.
"""
        return prompt
    
    def _generate_fallback_market_analysis(self, market_data: Dict[str, Any]) -> Dict[str, Any]:
        """기본 시장 분석 생성 (AI 실패 시)"""
        current_price = market_data.get('current_price', 0)
        buy_price = market_data.get('buy_price', 0)
        sell_price = market_data.get('sell_price', 0)
        volatility = market_data.get('volatility', 0)
        
        # 추천 결정
        if current_price <= buy_price * 1.02:
            recommendation = 'BUY'
            reasoning = '현재가가 추천 매수가 근처에 있어 매수 기회로 판단됩니다.'
        elif current_price >= sell_price * 0.98:
            recommendation = 'SELL'
            reasoning = '현재가가 추천 매도가 근처에 있어 수익 실현 시점으로 판단됩니다.'
        else:
            recommendation = 'HOLD'
            reasoning = '현재가가 적정 범위에 있어 관망하는 것이 좋겠습니다.'
        
        # 변동성 기반 위험 평가
        if volatility > 7:
            risk_level = '높은 변동성으로 위험도가 높습니다.'
        elif volatility > 4:
            risk_level = '보통 수준의 변동성입니다.'
        else:
            risk_level = '낮은 변동성으로 안정적입니다.'
        
        return {
            'confidence': 0.5,
            'reasoning': reasoning,
            'market_context': '기술적 분석 기반 일반적인 시장 분석',
            'risk_assessment': risk_level,
            'recommendation': recommendation,
            'holding_period': '3-6개월',
            'key_factors': [
                f'현재가: {current_price:,.0f}원',
                f'변동성: {volatility:.1f}%',
                '기술적 지표 기반 분석'
            ],
            'analysis_timestamp': datetime.now().isoformat(),
            'is_fallback': True
        } 