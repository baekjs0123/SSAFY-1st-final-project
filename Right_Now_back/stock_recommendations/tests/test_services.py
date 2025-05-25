import pytest
from unittest.mock import Mock, patch, MagicMock
from decimal import Decimal
from django.utils import timezone

from stock_recommendations.services import FSCStockAPIClient, StockDataService, StockPriceAnalyzer
from stock_recommendations.ai_analysis import StockAnalysisService
from stock_recommendations.models import StockSymbol, StockQuote, StockCandle
from .factories import UserFactory, StockSymbolFactory, UserSubscriptionFactory


@pytest.mark.django_db
class TestFSCStockAPIClient:
    """금융위원회 주식시세정보 API 클라이언트 테스트"""
    
    def setup_method(self):
        """테스트 설정"""
        with patch('stock_recommendations.services.getattr') as mock_getattr:
            mock_getattr.return_value = 'test-api-key'
            self.client = FSCStockAPIClient()
    
    @patch('requests.Session.get')
    def test_get_stock_price_info(self, mock_get):
        """주식 시세 정보 조회 테스트"""
        # Mock 응답 설정
        mock_response = Mock()
        mock_response.json.return_value = {
            'response': {
                'header': {'resultCode': '00', 'resultMsg': 'NORMAL SERVICE.'},
                'body': {
                    'items': {
                        'item': [
                            {
                                'basDt': '20231201',
                                'srtnCd': '005930',
                                'itmsNm': '삼성전자',
                                'mrktCtg': 'KOSPI',
                                'clpr': '71000',
                                'vs': '1000',
                                'fltRt': '1.43',
                                'mkp': '70500',
                                'hipr': '71500',
                                'lopr': '70000',
                                'trqu': '15000000',
                                'trPrc': '1065000000000'
                            }
                        ]
                    }
                }
            }
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        # 테스트 실행
        result = self.client.get_stock_price_info('005930')
        
        # 검증
        assert result['response']['header']['resultCode'] == '00'
        items = result['response']['body']['items']['item']
        assert len(items) == 1
        assert items[0]['srtnCd'] == '005930'
        assert items[0]['itmsNm'] == '삼성전자'
    
    @patch('requests.Session.get')
    def test_search_stock_by_name(self, mock_get):
        """종목명으로 주식 검색 테스트"""
        mock_response = Mock()
        mock_response.json.return_value = {
            'response': {
                'body': {
                    'items': {
                        'item': [
                            {
                                'srtnCd': '005930',
                                'itmsNm': '삼성전자',
                                'mrktCtg': 'KOSPI',
                                'clpr': '71000'
                            },
                            {
                                'srtnCd': '207940',
                                'itmsNm': '삼성바이오로직스',
                                'mrktCtg': 'KOSPI',
                                'clpr': '850000'
                            }
                        ]
                    }
                }
            }
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        results = self.client.search_stock_by_name('삼성')
        
        assert len(results) == 2
        assert results[0]['itmsNm'] == '삼성전자'
        assert results[1]['itmsNm'] == '삼성바이오로직스'
    
    @patch('requests.Session.get')
    def test_api_error_handling(self, mock_get):
        """API 오류 처리 테스트"""
        mock_get.side_effect = Exception("API Error")
        
        with pytest.raises(Exception):
            self.client.get_stock_price_info('INVALID')


@pytest.mark.django_db
class TestStockPriceAnalyzer:
    """주식 가격 분석기 테스트"""
    
    def test_calculate_support_resistance(self):
        """지지선/저항선 계산 테스트"""
        price_data = [
            {'hipr': '72000', 'lopr': '70000', 'clpr': '71000'},
            {'hipr': '71500', 'lopr': '69500', 'clpr': '70500'},
            {'hipr': '71000', 'lopr': '69000', 'clpr': '70000'},
        ]
        
        result = StockPriceAnalyzer.calculate_support_resistance(price_data)
        
        assert 'support' in result
        assert 'resistance' in result
        assert result['support'] > 0
        assert result['resistance'] > 0
    
    def test_calculate_moving_averages(self):
        """이동평균선 계산 테스트"""
        price_data = [
            {'clpr': '71000'},
            {'clpr': '70500'},
            {'clpr': '70000'},
            {'clpr': '69500'},
            {'clpr': '69000'},
            {'clpr': '68500'},
        ]
        
        result = StockPriceAnalyzer.calculate_moving_averages(price_data)
        
        assert 'ma5' in result
        assert 'ma20' in result
        assert result['ma5'] > 0
    
    def test_generate_recommendations(self):
        """추천 생성 테스트"""
        price_data = [
            {
                'clpr': '71000', 'hipr': '72000', 'lopr': '70000',
                'mkp': '70500', 'vs': '1000', 'fltRt': '1.43'
            },
            {'clpr': '70500', 'hipr': '71500', 'lopr': '69500'},
            {'clpr': '70000', 'hipr': '71000', 'lopr': '69000'},
        ]
        
        result = StockPriceAnalyzer.generate_recommendations('005930', price_data)
        
        assert 'buy_price' in result
        assert 'sell_price' in result
        assert 'current_price' in result
        assert 'analysis' in result
        assert result['buy_price'] > 0
        assert result['sell_price'] > 0


@pytest.mark.django_db
class TestStockDataService:
    """주식 데이터 서비스 테스트"""
    
    def setup_method(self):
        """테스트 설정"""
        with patch('stock_recommendations.services.FSCStockAPIClient'):
            self.service = StockDataService()
    
    def test_sync_stock_symbols(self):
        """주식 심볼 동기화 테스트"""
        count = self.service.sync_stock_symbols()
        
        assert count >= 0
        # 주요 종목들이 생성되었는지 확인
        assert StockSymbol.objects.filter(symbol='005930').exists()
        assert StockSymbol.objects.filter(symbol='000660').exists()
    
    @patch.object(FSCStockAPIClient, 'get_stock_price_info')
    def test_update_quote(self, mock_get_price):
        """시세 업데이트 테스트"""
        symbol = StockSymbolFactory(symbol='005930')
        
        mock_get_price.return_value = {
            'response': {
                'body': {
                    'items': {
                        'item': [
                            {
                                'clpr': '71000',
                                'vs': '1000',
                                'fltRt': '1.43',
                                'hipr': '72000',
                                'lopr': '70000',
                                'mkp': '70500',
                                'trqu': '15000000'
                            }
                        ]
                    }
                }
            }
        }
        
        quote = self.service.update_quote('005930')
        
        assert quote is not None
        assert quote.current_price == Decimal('71000')
        assert quote.change == Decimal('1000')
        assert quote.symbol == symbol
    
    @patch.object(FSCStockAPIClient, 'get_stock_price_info')
    def test_get_price_analysis(self, mock_get_price):
        """가격 분석 테스트"""
        StockSymbolFactory(symbol='005930')
        
        mock_get_price.return_value = {
            'response': {
                'body': {
                    'items': {
                        'item': [
                            {
                                'basDt': '20231201',
                                'srtnCd': '005930',
                                'itmsNm': '삼성전자',
                                'mrktCtg': 'KOSPI',
                                'clpr': '71000',
                                'vs': '1000',
                                'fltRt': '1.43',
                                'hipr': '72000',
                                'lopr': '70000',
                                'mkp': '70500',
                                'trqu': '15000000',
                                'trPrc': '1065000000000',
                                'mrktTotAmt': '4260000000000000'
                            }
                        ]
                    }
                }
            }
        }
        
        result = self.service.get_price_analysis('005930')
        
        assert 'buy_price' in result
        assert 'sell_price' in result
        assert 'stock_name' in result
        assert result['stock_name'] == '삼성전자'
    
    @patch.object(FSCStockAPIClient, 'search_stock_by_name')
    def test_search_stocks(self, mock_search):
        """주식 검색 테스트"""
        # DB에 테스트 데이터 생성
        StockSymbolFactory(symbol='005930', description='삼성전자')
        
        mock_search.return_value = [
            {
                'srtnCd': '005930',
                'itmsNm': '삼성전자',
                'mrktCtg': 'KOSPI',
                'clpr': '71000'
            }
        ]
        
        results = self.service.search_stocks('삼성')
        
        assert len(results) >= 1
        # API 결과가 포함되어 있는지 확인
        api_result = next((r for r in results if r['source'] == 'api'), None)
        assert api_result is not None
        assert api_result['symbol'] == '005930'


@pytest.mark.django_db  
class TestStockAnalysisService:
    """주식 분석 서비스 테스트"""
    
    def setup_method(self):
        """테스트 설정"""
        with patch('openai.OpenAI'):
            self.service = StockAnalysisService()
    
    @patch('openai.OpenAI')
    def test_analyze_stock_with_market_data(self, mock_openai):
        """시장 데이터 분석 테스트"""
        mock_client = Mock()
        mock_openai.return_value = mock_client
        
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = '''
        {
            "confidence": 0.75,
            "reasoning": "기술적 분석 결과 매수 신호",
            "market_context": "상승 추세 지속",
            "risk_assessment": "중간 위험도",
            "recommendation": "BUY",
            "holding_period": "3-6개월",
            "key_factors": ["이동평균선 상향", "거래량 증가", "지지선 확인"]
        }
        '''
        mock_client.chat.completions.create.return_value = mock_response
        
        market_data = {
            'current_price': 71000,
            'buy_price': 69000,
            'sell_price': 73000,
            'stock_name': '삼성전자',
            'volatility': 2.5
        }
        
        result = self.service.analyze_stock_with_market_data(
            '005930', market_data, 'medium', 1000000
        )
        
        assert result['confidence'] == 0.75
        assert result['recommendation'] == 'BUY'
        assert 'market_data_summary' in result
    
    def test_fallback_market_analysis(self):
        """기본 시장 분석 테스트"""
        market_data = {
            'current_price': 71000,
            'buy_price': 69000,
            'sell_price': 73000,
            'volatility': 2.5
        }
        
        result = self.service._generate_fallback_market_analysis(market_data)
        
        assert result['recommendation'] == 'HOLD'  # 현재가가 중간 범위
        assert result['confidence'] == 0.5
        assert result['is_fallback'] is True 