import pytest
import json
from decimal import Decimal
from unittest.mock import patch, Mock
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status

from stock_recommendations.models import UserSubscription, StockSymbol, StockRecommendation
from .factories import (
    UserFactory, UserSubscriptionFactory, StockSymbolFactory, 
    StockRecommendationFactory
)

User = get_user_model()


@pytest.mark.django_db
class TestStockRecommendationAPI:
    """주식 추천 API 테스트"""
    
    def setup_method(self):
        """테스트 설정"""
        self.client = APIClient()
        self.user = UserFactory()
        self.subscription = UserSubscriptionFactory(user=self.user)
        self.client.force_authenticate(user=self.user)
    
    def test_get_subscription_status(self):
        """구독 상태 조회 테스트"""
        url = reverse('stock_recommendations:subscription-status')
        response = self.client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data['subscription_type'] == 'basic'
        assert data['is_active'] is True
        assert data['api_calls_count'] == 0
        assert data['api_calls_limit'] == 100
    
    def test_get_subscription_status_unauthenticated(self):
        """비인증 사용자 구독 상태 조회 테스트"""
        self.client.logout()
        url = reverse('stock_recommendations:subscription-status')
        response = self.client.get(url)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_search_stocks(self):
        """주식 검색 테스트"""
        # 테스트 데이터 생성
        StockSymbolFactory(symbol='005930.KS', description='삼성전자')
        StockSymbolFactory(symbol='000660.KS', description='SK하이닉스')
        
        url = reverse('stock_recommendations:search-stocks')
        response = self.client.get(url, {'query': '삼성'})
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 1
        assert data[0]['symbol'] == '005930.KS'
        assert data[0]['description'] == '삼성전자'
    
    def test_search_stocks_empty_query(self):
        """빈 검색어 테스트"""
        url = reverse('stock_recommendations:search-stocks')
        response = self.client.get(url, {'query': ''})
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    @patch('stock_recommendations.services.StockDataService.get_current_quote')
    def test_get_stock_quote(self, mock_get_quote):
        """주식 시세 조회 테스트"""
        symbol = StockSymbolFactory(symbol='005930.KS')
        
        # Mock quote 객체 생성
        mock_quote = Mock()
        mock_quote.current_price = Decimal('50000')
        mock_quote.change = Decimal('1000')
        mock_quote.percent_change = Decimal('2.0')
        mock_quote.high_price = Decimal('52000')
        mock_quote.low_price = Decimal('48000')
        mock_quote.volume = 1000000
        mock_get_quote.return_value = mock_quote
        
        url = reverse('stock_recommendations:stock-quote', kwargs={'symbol': '005930.KS'})
        response = self.client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data['current_price'] == '50000.0000'
        assert data['change'] == '1000.0000'
        assert data['volume'] == 1000000
    
    def test_get_stock_quote_invalid_symbol(self):
        """존재하지 않는 심볼 조회 테스트"""
        url = reverse('stock_recommendations:stock-quote', kwargs={'symbol': 'INVALID'})
        response = self.client.get(url)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    @patch('stock_recommendations.ai_analysis.StockAnalysisService.analyze_stock_data')
    @patch('stock_recommendations.services.StockDataService.get_current_quote')
    @patch('stock_recommendations.services.StockDataService.get_historical_data')
    def test_create_recommendation(self, mock_historical, mock_quote, mock_analysis):
        """AI 추천 생성 테스트"""
        symbol = StockSymbolFactory(symbol='005930.KS')
        
        # Mock 설정
        mock_quote_obj = Mock()
        mock_quote_obj.current_price = Decimal('50000')
        mock_quote.return_value = mock_quote_obj
        
        mock_historical.return_value = [
            Mock(close_price=Decimal('49000'), volume=1000000)
        ]
        
        mock_analysis.return_value = {
            'buy_price': 47500,
            'sell_price': 55000,
            'confidence': 0.75,
            'reasoning': '기술적 분석 결과 매수 신호',
            'risk_level': 'medium',
            'holding_period': 'medium'
        }
        
        url = reverse('stock_recommendations:recommendations')
        data = {
            'symbol': '005930.KS',
            'user_profile': {
                'age': 30,
                'risk_tolerance': 'medium',
                'experience_level': 'beginner'
            }
        }
        
        response = self.client.post(url, data, format='json')
        
        assert response.status_code == status.HTTP_201_CREATED
        response_data = response.json()
        assert response_data['symbol'] == '005930.KS'
        assert response_data['status'] == 'completed'
        assert response_data['recommended_buy_price'] == '47500.0000'
        assert response_data['confidence_score'] == '0.7500'
        
        # 데이터베이스 확인
        recommendation = StockRecommendation.objects.get(id=response_data['id'])
        assert recommendation.user == self.user
        assert recommendation.symbol == symbol
    
    def test_create_recommendation_api_limit_exceeded(self):
        """API 호출 한도 초과 테스트"""
        self.subscription.api_calls_count = 100  # 한도 초과
        self.subscription.save()
        
        symbol = StockSymbolFactory(symbol='005930.KS')
        
        url = reverse('stock_recommendations:recommendations')
        data = {
            'symbol': '005930.KS',
            'user_profile': {'age': 30}
        }
        
        response = self.client.post(url, data, format='json')
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert 'API 호출 한도' in response.json()['detail']
    
    def test_create_recommendation_invalid_symbol(self):
        """존재하지 않는 심볼로 추천 요청 테스트"""
        url = reverse('stock_recommendations:recommendations')
        data = {
            'symbol': 'INVALID',
            'user_profile': {'age': 30}
        }
        
        response = self.client.post(url, data, format='json')
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_list_recommendations(self):
        """추천 목록 조회 테스트"""
        symbol = StockSymbolFactory()
        rec1 = StockRecommendationFactory(user=self.user, symbol=symbol)
        rec2 = StockRecommendationFactory(user=self.user)
        
        # 다른 사용자의 추천 (결과에 포함되지 않아야 함)
        other_user = UserFactory()
        StockRecommendationFactory(user=other_user)
        
        url = reverse('stock_recommendations:recommendations')
        response = self.client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 2
        
        # 최신 순으로 정렬되어야 함
        assert data[0]['id'] == rec2.id
        assert data[1]['id'] == rec1.id
    
    def test_get_recommendation_detail(self):
        """추천 상세 조회 테스트"""
        symbol = StockSymbolFactory()
        recommendation = StockRecommendationFactory(user=self.user, symbol=symbol)
        
        url = reverse('stock_recommendations:recommendation-detail', 
                     kwargs={'pk': recommendation.id})
        response = self.client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data['id'] == recommendation.id
        assert data['symbol'] == symbol.symbol
        assert data['status'] == 'completed'
    
    def test_get_recommendation_detail_other_user(self):
        """다른 사용자 추천 조회 테스트 (권한 없음)"""
        other_user = UserFactory()
        recommendation = StockRecommendationFactory(user=other_user)
        
        url = reverse('stock_recommendations:recommendation-detail', 
                     kwargs={'pk': recommendation.id})
        response = self.client.get(url)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
class TestPermissions:
    """권한 시스템 테스트"""
    
    def setup_method(self):
        """테스트 설정"""
        self.client = APIClient()
    
    def test_unauthenticated_access(self):
        """비인증 접근 테스트"""
        urls = [
            reverse('stock_recommendations:subscription-status'),
            reverse('stock_recommendations:search-stocks'),
            reverse('stock_recommendations:recommendations'),
        ]
        
        for url in urls:
            response = self.client.get(url)
            assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_inactive_subscription(self):
        """비활성 구독 테스트"""
        user = UserFactory()
        subscription = UserSubscriptionFactory(user=user, is_active=False)
        self.client.force_authenticate(user=user)
        
        url = reverse('stock_recommendations:recommendations')
        data = {'symbol': '005930.KS', 'user_profile': {'age': 30}}
        
        response = self.client.post(url, data, format='json')
        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db  
class TestValidation:
    """데이터 검증 테스트"""
    
    def setup_method(self):
        """테스트 설정"""
        self.client = APIClient()
        self.user = UserFactory()
        self.subscription = UserSubscriptionFactory(user=self.user)
        self.client.force_authenticate(user=self.user)
    
    def test_create_recommendation_missing_fields(self):
        """필수 필드 누락 테스트"""
        url = reverse('stock_recommendations:recommendations')
        
        # 심볼 누락
        response = self.client.post(url, {'user_profile': {'age': 30}}, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        
        # 사용자 프로필 누락
        response = self.client.post(url, {'symbol': '005930.KS'}, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_create_recommendation_invalid_user_profile(self):
        """잘못된 사용자 프로필 테스트"""
        StockSymbolFactory(symbol='005930.KS')
        
        url = reverse('stock_recommendations:recommendations')
        data = {
            'symbol': '005930.KS',
            'user_profile': {
                'age': -1,  # 잘못된 나이
                'risk_tolerance': 'invalid'  # 잘못된 위험 허용도
            }
        }
        
        response = self.client.post(url, data, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST 