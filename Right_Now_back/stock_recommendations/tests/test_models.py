import pytest
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.db import IntegrityError
from datetime import timedelta

from stock_recommendations.models import (
    UserSubscription, StockSymbol, StockQuote, StockCandle, StockRecommendation
)
from .factories import (
    UserFactory, UserSubscriptionFactory, StockSymbolFactory,
    StockQuoteFactory, StockCandleFactory, StockRecommendationFactory
)

User = get_user_model()


@pytest.mark.django_db
class TestUserSubscription:
    """사용자 구독 모델 테스트"""
    
    def test_create_subscription(self):
        """구독 생성 테스트"""
        user = UserFactory()
        subscription = UserSubscriptionFactory(user=user)
        
        assert subscription.user == user
        assert subscription.subscription_type == 'basic'
        assert subscription.is_active is True
        assert subscription.api_calls_count == 0
        assert subscription.api_calls_limit == 100
    
    def test_is_subscription_valid(self):
        """구독 유효성 검사 테스트"""
        # 활성 구독
        subscription = UserSubscriptionFactory()
        assert subscription.is_subscription_valid() is True
        
        # 비활성 구독
        subscription.is_active = False
        assert subscription.is_subscription_valid() is False
        
        # 만료된 구독
        subscription.is_active = True
        subscription.end_date = timezone.now() - timedelta(days=1)
        assert subscription.is_subscription_valid() is False
    
    def test_can_make_api_call(self):
        """API 호출 가능 여부 테스트"""
        subscription = UserSubscriptionFactory()
        assert subscription.can_make_api_call() is True
        
        # 한도 초과
        subscription.api_calls_count = 100
        assert subscription.can_make_api_call() is False
        
        # 구독 만료
        subscription.api_calls_count = 0
        subscription.is_active = False
        assert subscription.can_make_api_call() is False
    
    def test_increment_api_calls(self):
        """API 호출 횟수 증가 테스트"""
        subscription = UserSubscriptionFactory()
        initial_count = subscription.api_calls_count
        
        subscription.increment_api_calls()
        subscription.refresh_from_db()
        
        assert subscription.api_calls_count == initial_count + 1


@pytest.mark.django_db
class TestStockSymbol:
    """주식 심볼 모델 테스트"""
    
    def test_create_stock_symbol(self):
        """주식 심볼 생성 테스트"""
        symbol = StockSymbolFactory(
            symbol='005930',
            description='삼성전자',
            exchange='KRX'
        )
        
        assert symbol.symbol == '005930'
        assert symbol.description == '삼성전자'
        assert symbol.exchange == 'KRX'
        assert symbol.is_active is True
    
    def test_unique_symbol_constraint(self):
        """심볼 유니크 제약 조건 테스트"""
        StockSymbolFactory(symbol='005930')
        
        with pytest.raises(IntegrityError):
            StockSymbolFactory(symbol='005930')


@pytest.mark.django_db
class TestStockQuote:
    """주식 시세 모델 테스트"""
    
    def test_create_stock_quote(self):
        """주식 시세 생성 테스트"""
        symbol = StockSymbolFactory()
        quote = StockQuoteFactory(symbol=symbol)
        
        assert quote.symbol == symbol
        assert quote.current_price > 0
        assert quote.volume > 0
        assert quote.timestamp > 0
    
    def test_stock_quote_relationships(self):
        """주식 시세 관계 테스트"""
        symbol = StockSymbolFactory()
        quote1 = StockQuoteFactory(symbol=symbol)
        quote2 = StockQuoteFactory(symbol=symbol)
        
        assert symbol.quotes.count() == 2
        assert quote1 in symbol.quotes.all()
        assert quote2 in symbol.quotes.all()


@pytest.mark.django_db
class TestStockCandle:
    """캔들 데이터 모델 테스트"""
    
    def test_create_stock_candle(self):
        """캔들 데이터 생성 테스트"""
        symbol = StockSymbolFactory()
        candle = StockCandleFactory(symbol=symbol)
        
        assert candle.symbol == symbol
        assert candle.open_price > 0
        assert candle.high_price >= candle.low_price
        assert candle.volume > 0
        assert candle.resolution == 'D'
    
    def test_unique_candle_constraint(self):
        """캔들 데이터 유니크 제약 조건 테스트"""
        symbol = StockSymbolFactory()
        timestamp = int(timezone.now().timestamp())
        
        StockCandleFactory(symbol=symbol, timestamp=timestamp, resolution='D')
        
        with pytest.raises(IntegrityError):
            StockCandleFactory(symbol=symbol, timestamp=timestamp, resolution='D')


@pytest.mark.django_db
class TestStockRecommendation:
    """주식 추천 모델 테스트"""
    
    def test_create_stock_recommendation(self):
        """주식 추천 생성 테스트"""
        user = UserFactory()
        symbol = StockSymbolFactory()
        recommendation = StockRecommendationFactory(
            user=user,
            symbol=symbol
        )
        
        assert recommendation.user == user
        assert recommendation.symbol == symbol
        assert recommendation.status == 'completed'
        assert recommendation.confidence_score is not None
        assert 'reasoning' in recommendation.analysis_data
        assert 'age' in recommendation.user_profile_data
    
    def test_stock_recommendation_relationships(self):
        """주식 추천 관계 테스트"""
        user = UserFactory()
        symbol = StockSymbolFactory()
        
        rec1 = StockRecommendationFactory(user=user, symbol=symbol)
        rec2 = StockRecommendationFactory(user=user)
        
        # 사용자와의 관계
        assert user.stock_recommendations.count() == 2
        assert rec1 in user.stock_recommendations.all()
        
        # 심볼과의 관계
        assert symbol.recommendations.count() == 1
        assert rec1 in symbol.recommendations.all()
    
    def test_recommendation_status_choices(self):
        """추천 상태 선택 항목 테스트"""
        valid_statuses = ['pending', 'completed', 'failed']
        
        for status in valid_statuses:
            recommendation = StockRecommendationFactory(status=status)
            assert recommendation.status == status 