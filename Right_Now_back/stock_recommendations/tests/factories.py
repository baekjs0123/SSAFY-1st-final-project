import factory
from decimal import Decimal
from django.utils import timezone
from django.contrib.auth import get_user_model
from stock_recommendations.models import (
    UserSubscription, StockSymbol, StockQuote, StockCandle, StockRecommendation
)

User = get_user_model()


class UserFactory(factory.django.DjangoModelFactory):
    """사용자 팩토리"""
    class Meta:
        model = User
    
    username = factory.Sequence(lambda n: f'testuser{n}')
    email = factory.Faker('email')
    first_name = factory.Faker('first_name')
    last_name = factory.Faker('last_name')


class UserSubscriptionFactory(factory.django.DjangoModelFactory):
    """구독 팩토리"""
    class Meta:
        model = UserSubscription
    
    user = factory.SubFactory(UserFactory)
    subscription_type = 'basic'
    is_active = True
    start_date = factory.LazyFunction(timezone.now)
    api_calls_count = 0
    api_calls_limit = 100


class StockSymbolFactory(factory.django.DjangoModelFactory):
    """주식 심볼 팩토리"""
    class Meta:
        model = StockSymbol
    
    symbol = factory.Sequence(lambda n: f'TEST{n:03d}')
    description = factory.Faker('company')
    display_symbol = factory.SelfAttribute('symbol')
    exchange = 'KRX'
    type = 'Common Stock'
    currency = 'KRW'
    is_active = True


class StockQuoteFactory(factory.django.DjangoModelFactory):
    """주식 시세 팩토리"""
    class Meta:
        model = StockQuote
    
    symbol = factory.SubFactory(StockSymbolFactory)
    current_price = factory.LazyFunction(lambda: Decimal('50000.00'))
    change = factory.LazyFunction(lambda: Decimal('1000.00'))
    percent_change = factory.LazyFunction(lambda: Decimal('2.00'))
    high_price = factory.LazyFunction(lambda: Decimal('52000.00'))
    low_price = factory.LazyFunction(lambda: Decimal('48000.00'))
    open_price = factory.LazyFunction(lambda: Decimal('49000.00'))
    previous_close = factory.LazyFunction(lambda: Decimal('49000.00'))
    volume = 1000000
    timestamp = factory.LazyFunction(lambda: int(timezone.now().timestamp()))


class StockCandleFactory(factory.django.DjangoModelFactory):
    """캔들 데이터 팩토리"""
    class Meta:
        model = StockCandle
    
    symbol = factory.SubFactory(StockSymbolFactory)
    timestamp = factory.LazyFunction(lambda: int(timezone.now().timestamp()))
    open_price = factory.LazyFunction(lambda: Decimal('49000.00'))
    high_price = factory.LazyFunction(lambda: Decimal('52000.00'))
    low_price = factory.LazyFunction(lambda: Decimal('48000.00'))
    close_price = factory.LazyFunction(lambda: Decimal('50000.00'))
    volume = 1000000
    resolution = 'D'


class StockRecommendationFactory(factory.django.DjangoModelFactory):
    """주식 추천 팩토리"""
    class Meta:
        model = StockRecommendation
    
    user = factory.SubFactory(UserFactory)
    symbol = factory.SubFactory(StockSymbolFactory)
    current_price = factory.LazyFunction(lambda: Decimal('50000.00'))
    recommended_buy_price = factory.LazyFunction(lambda: Decimal('47500.00'))
    recommended_sell_price = factory.LazyFunction(lambda: Decimal('55000.00'))
    confidence_score = factory.LazyFunction(lambda: Decimal('0.75'))
    analysis_data = factory.LazyFunction(lambda: {
        'reasoning': 'Test analysis',
        'risk_level': 'medium',
        'holding_period': 'medium'
    })
    user_profile_data = factory.LazyFunction(lambda: {
        'age': 30,
        'risk_tolerance': 'medium',
        'experience_level': 'beginner'
    })
    status = 'completed'
    completed_at = factory.LazyFunction(timezone.now) 