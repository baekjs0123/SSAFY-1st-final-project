from django.db import models
from django.conf import settings
from django.utils import timezone
import json


class UserSubscription(models.Model):
    """사용자 구독 정보"""
    SUBSCRIPTION_TYPES = [
        ('basic', 'Basic'),
        ('premium', 'Premium'),
        ('enterprise', 'Enterprise'),
    ]
    
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='stock_subscription')
    subscription_type = models.CharField(max_length=20, choices=SUBSCRIPTION_TYPES, default='basic')
    is_active = models.BooleanField(default=True)
    start_date = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField(null=True, blank=True)
    api_calls_count = models.IntegerField(default=0)
    api_calls_limit = models.IntegerField(default=100)  # 월간 API 호출 제한
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def is_subscription_valid(self):
        """구독이 유효한지 확인"""
        if not self.is_active:
            return False
        if self.end_date and timezone.now() > self.end_date:
            return False
        return True

    def can_make_api_call(self):
        """API 호출 가능 여부 확인"""
        return self.is_subscription_valid() and self.api_calls_count < self.api_calls_limit

    def increment_api_calls(self):
        """API 호출 횟수 증가"""
        self.api_calls_count += 1
        self.save()

    def __str__(self):
        return f"{self.user.username} - {self.subscription_type}"


class StockSymbol(models.Model):
    """주식 심볼 정보"""
    symbol = models.CharField(max_length=20, unique=True, db_index=True)
    description = models.CharField(max_length=200, blank=True)
    display_symbol = models.CharField(max_length=50, blank=True)
    exchange = models.CharField(max_length=10, db_index=True)  # KRX, NASDAQ, NYSE 등
    type = models.CharField(max_length=20, blank=True)  # Common Stock, ETF 등
    currency = models.CharField(max_length=3, default='KRW')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.symbol} - {self.description}"

    class Meta:
        indexes = [
            models.Index(fields=['exchange', 'symbol']),
        ]


class StockQuote(models.Model):
    """실시간 주식 시세"""
    symbol = models.ForeignKey(StockSymbol, on_delete=models.CASCADE, related_name='quotes')
    current_price = models.DecimalField(max_digits=15, decimal_places=4)
    change = models.DecimalField(max_digits=15, decimal_places=4)
    percent_change = models.DecimalField(max_digits=8, decimal_places=4)
    high_price = models.DecimalField(max_digits=15, decimal_places=4)
    low_price = models.DecimalField(max_digits=15, decimal_places=4)
    open_price = models.DecimalField(max_digits=15, decimal_places=4)
    previous_close = models.DecimalField(max_digits=15, decimal_places=4)
    volume = models.BigIntegerField(default=0)
    timestamp = models.BigIntegerField()  # Unix timestamp from Finnhub
    retrieved_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.symbol.symbol} - {self.current_price}"

    class Meta:
        indexes = [
            models.Index(fields=['symbol', '-retrieved_at']),
        ]


class StockCandle(models.Model):
    """주식 캔들 데이터 (OHLCV)"""
    symbol = models.ForeignKey(StockSymbol, on_delete=models.CASCADE, related_name='candles')
    timestamp = models.BigIntegerField(db_index=True)  # Unix timestamp
    open_price = models.DecimalField(max_digits=15, decimal_places=4)
    high_price = models.DecimalField(max_digits=15, decimal_places=4)
    low_price = models.DecimalField(max_digits=15, decimal_places=4)
    close_price = models.DecimalField(max_digits=15, decimal_places=4)
    volume = models.BigIntegerField()
    resolution = models.CharField(max_length=5, default='D')  # D, W, M, 1, 5, 15, 30, 60
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.symbol.symbol} - {self.timestamp}"

    class Meta:
        unique_together = ['symbol', 'timestamp', 'resolution']
        indexes = [
            models.Index(fields=['symbol', 'timestamp']),
            models.Index(fields=['symbol', 'resolution', 'timestamp']),
        ]


class StockRecommendation(models.Model):
    """AI 추천 매수/매도가"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='stock_recommendations', null=True, blank=True)
    symbol = models.ForeignKey(StockSymbol, on_delete=models.CASCADE, related_name='recommendations')
    current_price = models.DecimalField(max_digits=15, decimal_places=4)
    recommended_buy_price = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True)
    recommended_sell_price = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True)
    confidence_score = models.DecimalField(max_digits=5, decimal_places=4, null=True, blank=True)  # 0~1
    analysis_data = models.JSONField(default=dict)  # OpenAI 분석 결과 저장
    user_profile_data = models.JSONField(default=dict)  # 사용자 프로필 정보
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    error_message = models.TextField(blank=True)
    requested_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        user_info = self.user.username if self.user else "anonymous"
        return f"{user_info} - {self.symbol.symbol} - {self.status}"

    class Meta:
        indexes = [
            models.Index(fields=['user', '-requested_at']),
            models.Index(fields=['symbol', '-requested_at']),
        ]
