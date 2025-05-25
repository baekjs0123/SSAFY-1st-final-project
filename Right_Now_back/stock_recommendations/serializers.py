from rest_framework import serializers
from .models import UserSubscription, StockSymbol, StockQuote, StockCandle, StockRecommendation


class UserSubscriptionSerializer(serializers.ModelSerializer):
    """사용자 구독 정보 시리얼라이저"""
    
    class Meta:
        model = UserSubscription
        fields = [
            'id', 'subscription_type', 'is_active', 'start_date', 'end_date',
            'api_calls_count', 'api_calls_limit', 'created_at'
        ]
        read_only_fields = ['id', 'api_calls_count', 'created_at']


class StockSymbolSerializer(serializers.ModelSerializer):
    """주식 심볼 시리얼라이저"""
    
    class Meta:
        model = StockSymbol
        fields = [
            'id', 'symbol', 'description', 'display_symbol', 'exchange',
            'type', 'currency', 'is_active'
        ]
        read_only_fields = ['id']


class StockQuoteSerializer(serializers.ModelSerializer):
    """주식 시세 시리얼라이저"""
    symbol = StockSymbolSerializer(read_only=True)
    
    class Meta:
        model = StockQuote
        fields = [
            'id', 'symbol', 'current_price', 'change', 'percent_change',
            'high_price', 'low_price', 'open_price', 'previous_close',
            'volume', 'timestamp', 'retrieved_at'
        ]
        read_only_fields = ['id', 'retrieved_at']


class StockCandleSerializer(serializers.ModelSerializer):
    """캔들 데이터 시리얼라이저"""
    symbol = StockSymbolSerializer(read_only=True)
    date = serializers.SerializerMethodField()
    
    class Meta:
        model = StockCandle
        fields = [
            'id', 'symbol', 'timestamp', 'date', 'open_price', 'high_price',
            'low_price', 'close_price', 'volume', 'resolution'
        ]
        read_only_fields = ['id']
    
    def get_date(self, obj):
        """타임스탬프를 날짜로 변환"""
        from datetime import datetime
        return datetime.fromtimestamp(obj.timestamp).strftime('%Y-%m-%d')


class StockRecommendationSerializer(serializers.ModelSerializer):
    """주식 추천 시리얼라이저"""
    symbol = StockSymbolSerializer(read_only=True)
    user = serializers.StringRelatedField(read_only=True)
    
    class Meta:
        model = StockRecommendation
        fields = [
            'id', 'user', 'symbol', 'current_price', 'recommended_buy_price',
            'recommended_sell_price', 'confidence_score', 'analysis_data',
            'user_profile_data', 'status', 'error_message', 'requested_at',
            'completed_at'
        ]
        read_only_fields = [
            'id', 'user', 'current_price', 'recommended_buy_price',
            'recommended_sell_price', 'confidence_score', 'analysis_data',
            'status', 'error_message', 'requested_at', 'completed_at'
        ]


class StockRecommendationRequestSerializer(serializers.Serializer):
    """주식 추천 요청 시리얼라이저"""
    symbol = serializers.CharField(max_length=20, help_text="주식 심볼 (예: 005930:KRX)")
    user_profile = serializers.DictField(
        required=False,
        help_text="사용자 프로필 정보 (age, risk_tolerance, experience_level 등)"
    )
    
    def validate_symbol(self, value):
        """심볼 유효성 검증"""
        # 콜론으로 구분된 형식 체크 (예: 005930:KRX)
        if ':' not in value:
            raise serializers.ValidationError("심볼은 'symbol:exchange' 형식이어야 합니다. (예: 005930:KRX)")
        
        symbol_part, exchange_part = value.split(':', 1)
        if not symbol_part or not exchange_part:
            raise serializers.ValidationError("유효하지 않은 심볼 형식입니다.")
        
        return value
    
    def validate_user_profile(self, value):
        """사용자 프로필 유효성 검증"""
        if not value:
            # 기본값 설정
            return {
                'age': 30,
                'risk_tolerance': 'medium',
                'experience_level': 'beginner',
                'investment_horizon': 'medium'
            }
        
        # 필수 필드 기본값 설정
        defaults = {
            'age': 30,
            'risk_tolerance': 'medium',
            'experience_level': 'beginner',
            'investment_horizon': 'medium'
        }
        
        for key, default_value in defaults.items():
            if key not in value:
                value[key] = default_value
        
        # 값 유효성 검증
        if 'age' in value:
            try:
                age = int(value['age'])
                if age < 18 or age > 100:
                    raise serializers.ValidationError("나이는 18세 이상 100세 이하여야 합니다.")
                value['age'] = age
            except (ValueError, TypeError):
                raise serializers.ValidationError("나이는 숫자여야 합니다.")
        
        if 'risk_tolerance' in value:
            valid_risk_levels = ['low', 'medium', 'high']
            if value['risk_tolerance'] not in valid_risk_levels:
                raise serializers.ValidationError(f"위험 성향은 {valid_risk_levels} 중 하나여야 합니다.")
        
        if 'experience_level' in value:
            valid_experience = ['beginner', 'intermediate', 'advanced']
            if value['experience_level'] not in valid_experience:
                raise serializers.ValidationError(f"투자 경험은 {valid_experience} 중 하나여야 합니다.")
        
        return value


class StockSearchSerializer(serializers.Serializer):
    """주식 검색 시리얼라이저"""
    query = serializers.CharField(max_length=100, help_text="검색할 주식명 또는 심볼")
    
    def validate_query(self, value):
        if len(value.strip()) < 1:
            raise serializers.ValidationError("검색어는 최소 1글자 이상이어야 합니다.")
        return value.strip()


class StockSearchResultSerializer(serializers.Serializer):
    """주식 검색 결과 시리얼라이저"""
    symbol = serializers.CharField()
    description = serializers.CharField()
    exchange = serializers.CharField()
    currency = serializers.CharField(required=False)
    type = serializers.CharField(required=False)
    source = serializers.CharField(help_text="데이터 소스: api 또는 db")


class StockDataSerializer(serializers.Serializer):
    """주식 데이터 응답 시리얼라이저"""
    symbol = serializers.CharField()
    description = serializers.CharField()
    exchange = serializers.CharField()
    currency = serializers.CharField()
    quote = StockQuoteSerializer(required=False)
    candles = StockCandleSerializer(many=True, required=False)
    updated_at = serializers.DateTimeField()


class SubscriptionStatusSerializer(serializers.Serializer):
    """구독 상태 시리얼라이저"""
    is_subscribed = serializers.BooleanField()
    subscription_type = serializers.CharField(required=False)
    api_calls_remaining = serializers.IntegerField(required=False)
    api_calls_limit = serializers.IntegerField(required=False)
    expires_at = serializers.DateTimeField(required=False) 