import requests
import logging
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from django.conf import settings
from django.utils import timezone
from django.db import models
from decimal import Decimal
import statistics
from .models import StockSymbol, StockQuote, StockCandle
from .mock_data import mock_data_generator

logger = logging.getLogger(__name__)


class FSCStockAPIClient:
    """금융위원회 주식시세정보 API 클라이언트"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or getattr(settings, 'FSC_STOCK_QUOTE_API_KEY', '')
        # API 키가 없어도 Mock 데이터로 작동하도록 수정
        if not self.api_key:
            logger.warning("FSC Stock Quote API key not found, using mock data")
        
        self.base_url = 'http://apis.data.go.kr/1160100/service/GetStockSecuritiesInfoService'
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def get_stock_price_info(self, stock_code: str, num_of_rows: int = 365, page_no: int = 1) -> Dict[str, Any]:
        """주식 시세 정보 조회 - 1년간 데이터 수집 (Mock 데이터 사용)"""
        try:
            # Mock 데이터 사용 (실제 API 키가 없거나 오류 발생 시)
            logger.info(f"Using mock data for stock price info: {stock_code}")
            data = mock_data_generator.get_mock_api_response(symbol=stock_code, num_of_rows=num_of_rows)
            
            logger.debug(f"Retrieved {num_of_rows} rows of mock stock price info for {stock_code}")
            return data
            
        except Exception as e:
            logger.error(f"Error generating mock stock price for {stock_code}: {e}")
            # 기본 응답 반환
            return {
                "response": {
                    "header": {"resultCode": "99", "resultMsg": "ERROR"},
                    "body": {"items": {"item": []}}
                }
            }
    
    def search_stock_by_name(self, stock_name: str, num_of_rows: int = 365, page_no: int = 1) -> List[Dict[str, Any]]:
        """종목명으로 주식 검색 - 365개 결과로 확장 (Mock 데이터 사용)"""
        try:
            # Mock 데이터 사용
            logger.info(f"Using mock data for stock search: {stock_name}")
            
            if stock_name and stock_name.strip():
                # 검색어가 있는 경우
                filtered_items = mock_data_generator.search_stocks_by_name(stock_name.strip())
            else:
                # 검색어가 없는 경우 전체 목록
                data = mock_data_generator.get_mock_api_response(num_of_rows=20)
                response_body = data.get('response', {}).get('body', {})
                
                items = []
                if response_body.get('items'):
                    items_data = response_body['items']
                    if isinstance(items_data, dict) and 'item' in items_data:
                        items = items_data['item']
                        if isinstance(items, dict):
                            items = [items]
                    elif isinstance(items_data, list):
                        items = items_data
                
                filtered_items = items[:20]
            
            logger.info(f"Found {len(filtered_items)} mock stocks matching '{stock_name}'")
            return filtered_items
            
        except Exception as e:
            logger.error(f"Error searching mock stocks for '{stock_name}': {e}")
            return []


class StockPriceAnalyzer:
    """주식 가격 분석 및 추천 서비스"""
    
    @staticmethod
    def calculate_support_resistance(price_data: List[Dict[str, Any]]) -> Dict[str, float]:
        """지지선과 저항선 계산"""
        if not price_data:
            return {'support': 0, 'resistance': 0}
        
        # 최근 데이터를 가격으로 변환
        high_prices = [float(item.get('hipr', 0)) for item in price_data if item.get('hipr')]
        low_prices = [float(item.get('lopr', 0)) for item in price_data if item.get('lopr')]
        close_prices = [float(item.get('clpr', 0)) for item in price_data if item.get('clpr')]
        
        if not high_prices or not low_prices:
            return {'support': 0, 'resistance': 0}
        
        # 지지선: 최근 저가들의 평균에서 표준편차만큼 아래
        support_level = statistics.mean(low_prices)
        if len(low_prices) > 1:
            support_level -= statistics.stdev(low_prices) * 0.5
        
        # 저항선: 최근 고가들의 평균에서 표준편차만큼 위
        resistance_level = statistics.mean(high_prices)
        if len(high_prices) > 1:
            resistance_level += statistics.stdev(high_prices) * 0.5
        
        return {
            'support': round(support_level, 0),
            'resistance': round(resistance_level, 0)
        }
    
    @staticmethod
    def calculate_moving_averages(price_data: List[Dict[str, Any]]) -> Dict[str, float]:
        """이동평균선 계산"""
        if not price_data:
            return {'ma5': 0, 'ma20': 0}
        
        close_prices = [float(item.get('clpr', 0)) for item in price_data if item.get('clpr')]
        
        ma5 = statistics.mean(close_prices[:5]) if len(close_prices) >= 5 else statistics.mean(close_prices)
        ma20 = statistics.mean(close_prices[:20]) if len(close_prices) >= 20 else statistics.mean(close_prices)
        
        return {
            'ma5': round(ma5, 0),
            'ma20': round(ma20, 0)
        }
    
    @staticmethod
    def calculate_volatility(price_data: List[Dict[str, Any]]) -> float:
        """변동성 계산"""
        if len(price_data) < 2:
            return 0.0
        
        price_changes = []
        for i in range(1, len(price_data)):
            current_price = float(price_data[i-1].get('clpr', 0))
            previous_price = float(price_data[i].get('clpr', 0))
            if current_price > 0 and previous_price > 0:
                change = abs((current_price - previous_price) / previous_price * 100)
                price_changes.append(change)
        
        return round(statistics.mean(price_changes), 2) if price_changes else 0.0
    
    @classmethod
    def generate_recommendations(cls, stock_code: str, price_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """매수/매도 추천 가격 생성 - 365일 데이터 기반 고도화된 분석"""
        if not price_data:
            return {
                'buy_price': 0, 
                'sell_price': 0, 
                'analysis': '데이터 부족',
                'confidence': 0,
                'strategy': 'none'
            }
        
        latest_data = price_data[0]  # 최신 데이터
        current_price = float(latest_data.get('clpr', 0))
        current_volume = float(latest_data.get('trqu', 0))
        
        if current_price <= 0:
            return {
                'buy_price': 0, 
                'sell_price': 0, 
                'analysis': '유효하지 않은 가격 데이터',
                'confidence': 0,
                'strategy': 'none'
            }
        
        # 기술적 분석
        support_resistance = cls.calculate_support_resistance(price_data)
        moving_averages = cls.calculate_moving_averages(price_data)
        volatility = cls.calculate_volatility(price_data)
        
        # 52주 최고/최저가 계산 (365일 데이터 활용)
        year_high = max(float(item.get('hipr', 0)) for item in price_data if item.get('hipr'))
        year_low = min(float(item.get('lopr', 0)) for item in price_data if item.get('lopr'))
        
        # 현재가 위치 분석 (52주 기준)
        price_position = (current_price - year_low) / (year_high - year_low) if year_high > year_low else 0.5
        
        # 거래량 분석 (최근 20일 평균 대비)
        recent_volumes = [float(item.get('trqu', 0)) for item in price_data[:20] if item.get('trqu')]
        avg_volume = statistics.mean(recent_volumes) if recent_volumes else current_volume
        volume_ratio = current_volume / avg_volume if avg_volume > 0 else 1.0
        
        # 전략 결정
        strategy = 'hold'  # 기본값
        confidence = 50  # 기본 신뢰도
        
        # 매수 추천가 계산 (다양한 지표 종합)
        buy_candidates = []
        
        # 1. 지지선 기반
        if support_resistance['support'] > 0:
            buy_candidates.append(support_resistance['support'])
        
        # 2. 이동평균 기반
        if moving_averages['ma20'] > 0:
            buy_candidates.append(moving_averages['ma20'] * 0.97)  # 20일 이평 3% 아래
        
        # 3. 52주 최저가 기반 (안전 마진)
        buy_candidates.append(year_low * 1.05)  # 52주 최저가 5% 위
        
        # 4. 현재가 기반 (변동성 고려)
        if volatility < 3.0:  # 변동성 낮음
            buy_candidates.append(current_price * 0.97)  # 3% 아래
        elif volatility < 7.0:  # 변동성 보통
            buy_candidates.append(current_price * 0.95)  # 5% 아래
        else:  # 변동성 높음
            buy_candidates.append(current_price * 0.92)  # 8% 아래
        
        # 매수가 결정 (유효한 가격 중 최적값)
        valid_buy_prices = [price for price in buy_candidates if price > 0]
        if valid_buy_prices:
            buy_price = round(statistics.median(valid_buy_prices), 0)
        else:
            buy_price = round(current_price * 0.95, 0)
        
        # 매도 추천가 계산
        sell_candidates = []
        
        # 1. 저항선 기반
        if support_resistance['resistance'] > current_price:
            sell_candidates.append(support_resistance['resistance'])
        
        # 2. 52주 최고가 기반
        if year_high > current_price:
            sell_candidates.append(year_high * 0.95)  # 52주 최고가 5% 아래
        
        # 3. 목표 수익률 기반 (위치에 따라 조정)
        if price_position < 0.3:  # 저가권
            target_return = 1.15  # 15% 목표
            strategy = 'buy'
            confidence = min(80, confidence + 20)
        elif price_position < 0.7:  # 중간권
            target_return = 1.10  # 10% 목표
            strategy = 'hold'
            confidence = min(70, confidence + 10)
        else:  # 고가권
            target_return = 1.05  # 5% 목표
            strategy = 'sell'
            confidence = min(75, confidence + 15)
        
        sell_candidates.append(current_price * target_return)
        
        # 매도가 결정
        valid_sell_prices = [price for price in sell_candidates if price > current_price]
        if valid_sell_prices:
            sell_price = round(statistics.median(valid_sell_prices), 0)
        else:
            sell_price = round(current_price * target_return, 0)
        
        # 거래량이 평균 대비 높으면 신뢰도 증가
        if volume_ratio > 1.5:
            confidence = min(90, confidence + 10)
        
        # 분석 텍스트 생성
        analysis_parts = []
        
        # 추세 분석
        if current_price > moving_averages['ma5'] > moving_averages['ma20']:
            analysis_parts.append("강한 상승 추세")
        elif current_price > moving_averages['ma5']:
            analysis_parts.append("단기 상승 추세")
        elif current_price < moving_averages['ma5'] < moving_averages['ma20']:
            analysis_parts.append("강한 하락 추세")
        else:
            analysis_parts.append("단기 하락 추세")
        
        # 가격 위치 분석
        if price_position < 0.2:
            analysis_parts.append("52주 최저가 근처 (매수 기회)")
        elif price_position > 0.8:
            analysis_parts.append("52주 최고가 근처 (주의 필요)")
        else:
            analysis_parts.append("적정 가격대")
        
        # 변동성 분석
        if volatility > 7.0:
            analysis_parts.append("높은 변동성")
        elif volatility < 3.0:
            analysis_parts.append("안정적 움직임")
        else:
            analysis_parts.append("보통 변동성")
        
        # 거래량 분석 추가
        if volume_ratio > 2.0:
            analysis_parts.append("거래량 급증")
        elif volume_ratio > 1.5:
            analysis_parts.append("거래량 증가")
        elif volume_ratio < 0.5:
            analysis_parts.append("거래량 감소")
        
        analysis = f"{', '.join(analysis_parts)}. 변동성: {volatility}%"
        
        return {
            'buy_price': int(buy_price),
            'sell_price': int(sell_price),
            'current_price': int(current_price),
            'year_high': int(year_high),
            'year_low': int(year_low),
            'support_level': int(support_resistance['support']),
            'resistance_level': int(support_resistance['resistance']),
            'ma5': int(moving_averages['ma5']),
            'ma20': int(moving_averages['ma20']),
            'volatility': volatility,
            'volume_ratio': round(volume_ratio, 2),
            'price_position': round(price_position * 100, 1),  # 백분율로 표시
            'strategy': strategy,
            'confidence': confidence,
            'analysis': analysis,
            'recommendation_reason': f"현재가 {int(current_price):,}원 기준으로 52주 가격대의 {round(price_position * 100, 1)}% 위치에 있습니다. {strategy.upper()} 전략을 {confidence}% 신뢰도로 추천합니다."
        }


class StockDataService:
    """주식 데이터 관리 서비스"""
    
    def __init__(self):
        self.fsc_client = FSCStockAPIClient()
        self.analyzer = StockPriceAnalyzer()
    
    def sync_stock_symbols(self, limit: int = 100) -> int:
        """주식 심볼을 데이터베이스에 동기화"""
        try:
            # 일반적인 주요 종목들을 먼저 동기화
            major_stocks = [
                {'code': '005930', 'name': '삼성전자'},
                {'code': '000660', 'name': 'SK하이닉스'},
                {'code': '051910', 'name': 'LG화학'},
                {'code': '035420', 'name': 'NAVER'},
                {'code': '207940', 'name': '삼성바이오로직스'},
                {'code': '005380', 'name': '현대차'},
                {'code': '006400', 'name': '삼성SDI'},
                {'code': '035720', 'name': '카카오'},
                {'code': '012330', 'name': '현대모비스'},
                {'code': '028260', 'name': '삼성물산'},
            ]
            
            created_count = 0
            
            for stock in major_stocks:
                symbol, created = StockSymbol.objects.get_or_create(
                    symbol=stock['code'],
                    defaults={
                        'description': stock['name'],
                        'display_symbol': stock['code'],
                        'exchange': 'KOSPI',
                        'type': 'Common Stock',
                        'currency': 'KRW',
                    }
                )
                if created:
                    created_count += 1
            
            logger.info(f"Synced major stocks: {created_count} new symbols")
            return created_count
            
        except Exception as e:
            logger.error(f"Error syncing stock symbols: {e}")
            raise
    
    def update_quote(self, symbol: str) -> Optional[StockQuote]:
        """특정 심볼의 실시간 시세 업데이트"""
        try:
            stock_symbol = StockSymbol.objects.get(symbol=symbol)
            price_data = self.fsc_client.get_stock_price_info(symbol, num_of_rows=1)
            
            # 응답에서 최신 데이터 추출
            items = []
            if price_data.get('response', {}).get('body', {}).get('items'):
                items_data = price_data['response']['body']['items']
                if isinstance(items_data, dict) and 'item' in items_data:
                    items = items_data['item']
                    if isinstance(items, dict):
                        items = [items]
            
            if not items:
                logger.warning(f"No quote data available for {symbol}")
                return None
            
            latest_item = items[0]
            
            quote = StockQuote.objects.create(
                symbol=stock_symbol,
                current_price=Decimal(str(latest_item.get('clpr', 0))),
                change=Decimal(str(latest_item.get('vs', '0').replace(',', ''))),
                percent_change=Decimal(str(latest_item.get('fltRt', 0))),
                high_price=Decimal(str(latest_item.get('hipr', 0))),
                low_price=Decimal(str(latest_item.get('lopr', 0))),
                open_price=Decimal(str(latest_item.get('mkp', 0))),
                previous_close=Decimal(str(latest_item.get('clpr', 0))),  # FSC API에서는 전일종가가 별도로 없음
                volume=int(latest_item.get('trqu', 0)),
                timestamp=int(time.time()),
            )
            
            logger.debug(f"Updated quote for {symbol}: {quote.current_price}")
            return quote
            
        except StockSymbol.DoesNotExist:
            logger.error(f"Stock symbol {symbol} not found in database")
            return None
        except Exception as e:
            logger.error(f"Error updating quote for {symbol}: {e}")
            raise
    
    def get_price_analysis(self, symbol: str, days: int = 365) -> Dict[str, Any]:
        """주식 가격 분석 및 추천 생성 - 365일 데이터 기반"""
        try:
            price_data = self.fsc_client.get_stock_price_info(symbol, num_of_rows=days)
            
            # 응답에서 데이터 추출
            items = []
            response_body = price_data.get('response', {}).get('body', {})
            
            if response_body.get('items'):
                items_data = response_body['items']
                if isinstance(items_data, dict) and 'item' in items_data:
                    items = items_data['item']
                    if isinstance(items, dict):
                        items = [items]
                elif isinstance(items_data, list):
                    items = items_data
            
            if not items:
                logger.warning(f"No data available for analysis: {symbol}")
                return {
                    'error': f'종목 {symbol}에 대한 분석 데이터가 없습니다.',
                    'recommendations': None
                }
            
            # 데이터 유효성 검증
            valid_items = []
            for item in items:
                if item.get('clpr') and float(item.get('clpr', 0)) > 0:
                    valid_items.append(item)
            
            if not valid_items:
                return {
                    'error': f'종목 {symbol}에 대한 유효한 가격 데이터가 없습니다.',
                    'recommendations': None
                }
            
            # 가격 분석 및 추천 생성
            recommendations = self.analyzer.generate_recommendations(symbol, valid_items)
            
            # 추가 정보
            latest_item = valid_items[0]
            
            # 기본 주식 정보 추가
            analysis_result = {
                'symbol': symbol,
                'stock_name': latest_item.get('itmsNm', ''),
                'market': latest_item.get('mrktCtg', ''),
                'base_date': latest_item.get('basDt', ''),
                'market_cap': latest_item.get('mrktTotAmt', 0),
                'trading_volume': latest_item.get('trqu', 0),
                'trading_value': latest_item.get('trPrc', 0),
                'isin_code': latest_item.get('isinCd', ''),
                'analysis_period': f"{len(valid_items)}일간 데이터",
                'data_quality': 'excellent' if len(valid_items) > 200 else 'good' if len(valid_items) > 100 else 'limited'
            }
            
            # 추천 결과 병합
            analysis_result.update(recommendations)
            
            logger.info(f"Successfully analyzed {symbol} with {len(valid_items)} valid data points")
            return analysis_result
            
        except Exception as e:
            logger.error(f"Error analyzing price for {symbol}: {e}")
            return {
                'error': f'분석 중 오류가 발생했습니다: {str(e)}',
                'recommendations': None
            }
    
    def search_stocks(self, query: str) -> List[Dict[str, Any]]:
        """주식 검색"""
        try:
            # API에서 검색
            api_results = self.fsc_client.search_stock_by_name(query)
            
            # 데이터베이스에서도 검색
            db_results = StockSymbol.objects.filter(
                models.Q(symbol__icontains=query) | 
                models.Q(description__icontains=query)
            ).values('symbol', 'description', 'exchange', 'currency')[:10]
            
            # 결과 합치기
            combined_results = []
            
            # API 결과 추가
            for result in api_results[:10]:
                combined_results.append({
                    'symbol': result.get('srtnCd', ''),
                    'description': result.get('itmsNm', ''),
                    'exchange': result.get('mrktCtg', 'KOSPI'),
                    'current_price': result.get('clpr', ''),
                    'change': result.get('vs', ''),
                    'change_rate': result.get('fltRt', ''),
                    'currency': 'KRW',
                    'source': 'api'
                })
            
            # DB 결과 추가 (중복 제거)
            for result in db_results:
                if not any(r['symbol'] == result['symbol'] for r in combined_results):
                    combined_results.append({
                        'symbol': result['symbol'],
                        'description': result['description'],
                        'exchange': result['exchange'],
                        'currency': result['currency'],
                        'source': 'db'
                    })
            
            return combined_results
            
        except Exception as e:
            logger.error(f"Error searching stocks for '{query}': {e}")
            raise
    
    def get_latest_quote(self, symbol: str) -> Optional[StockQuote]:
        """최신 시세 조회 (캐시된 데이터 우선, 없으면 API 호출)"""
        try:
            stock_symbol = StockSymbol.objects.get(symbol=symbol)
            
            # 최근 5분 이내 데이터가 있으면 사용
            recent_quote = stock_symbol.quotes.filter(
                retrieved_at__gte=timezone.now() - timedelta(minutes=5)
            ).first()
            
            if recent_quote:
                logger.debug(f"Using cached quote for {symbol}")
                return recent_quote
            
            # 없으면 새로 조회
            logger.debug(f"Fetching fresh quote for {symbol}")
            return self.update_quote(symbol)
            
        except StockSymbol.DoesNotExist:
            logger.error(f"Stock symbol {symbol} not found in database")
            return None
        except Exception as e:
            logger.error(f"Error getting latest quote for {symbol}: {e}")
            raise 