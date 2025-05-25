from django.contrib import admin
from .models import UserSubscription, StockSymbol, StockQuote, StockCandle, StockRecommendation


@admin.register(UserSubscription)
class UserSubscriptionAdmin(admin.ModelAdmin):
    list_display = ['user', 'subscription_type', 'is_active', 'api_calls_count', 'api_calls_limit', 'start_date']
    list_filter = ['subscription_type', 'is_active', 'start_date']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('구독 정보', {
            'fields': ('user', 'subscription_type', 'is_active')
        }),
        ('기간 정보', {
            'fields': ('start_date', 'end_date')
        }),
        ('API 사용량', {
            'fields': ('api_calls_count', 'api_calls_limit')
        }),
        ('메타데이터', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(StockSymbol)
class StockSymbolAdmin(admin.ModelAdmin):
    list_display = ['symbol', 'description', 'exchange', 'currency', 'is_active']
    list_filter = ['exchange', 'currency', 'is_active']
    search_fields = ['symbol', 'description']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('기본 정보', {
            'fields': ('symbol', 'description', 'display_symbol')
        }),
        ('거래소 정보', {
            'fields': ('exchange', 'type', 'currency')
        }),
        ('상태', {
            'fields': ('is_active',)
        }),
        ('메타데이터', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(StockQuote)
class StockQuoteAdmin(admin.ModelAdmin):
    list_display = ['symbol', 'current_price', 'change', 'percent_change', 'volume', 'retrieved_at']
    list_filter = ['symbol__exchange', 'retrieved_at']
    search_fields = ['symbol__symbol', 'symbol__description']
    readonly_fields = ['retrieved_at']
    ordering = ['-retrieved_at']
    
    fieldsets = (
        ('기본 정보', {
            'fields': ('symbol', 'current_price', 'change', 'percent_change')
        }),
        ('가격 정보', {
            'fields': ('high_price', 'low_price', 'open_price', 'previous_close')
        }),
        ('거래량 및 시간', {
            'fields': ('volume', 'timestamp', 'retrieved_at')
        }),
    )


@admin.register(StockCandle)
class StockCandleAdmin(admin.ModelAdmin):
    list_display = ['symbol', 'timestamp', 'open_price', 'high_price', 'low_price', 'close_price', 'volume', 'resolution']
    list_filter = ['symbol__exchange', 'resolution', 'created_at']
    search_fields = ['symbol__symbol', 'symbol__description']
    readonly_fields = ['created_at']
    ordering = ['-timestamp']
    
    fieldsets = (
        ('기본 정보', {
            'fields': ('symbol', 'timestamp', 'resolution')
        }),
        ('가격 데이터', {
            'fields': ('open_price', 'high_price', 'low_price', 'close_price')
        }),
        ('거래량 및 시간', {
            'fields': ('volume', 'created_at')
        }),
    )


@admin.register(StockRecommendation)
class StockRecommendationAdmin(admin.ModelAdmin):
    list_display = ['user', 'symbol', 'current_price', 'recommended_buy_price', 'recommended_sell_price', 'status', 'requested_at']
    list_filter = ['status', 'symbol__exchange', 'requested_at']
    search_fields = ['user__username', 'symbol__symbol', 'symbol__description']
    readonly_fields = ['requested_at', 'completed_at']
    ordering = ['-requested_at']
    
    fieldsets = (
        ('기본 정보', {
            'fields': ('user', 'symbol', 'status')
        }),
        ('가격 정보', {
            'fields': ('current_price', 'recommended_buy_price', 'recommended_sell_price', 'confidence_score')
        }),
        ('분석 데이터', {
            'fields': ('analysis_data', 'user_profile_data'),
            'classes': ('collapse',)
        }),
        ('오류 정보', {
            'fields': ('error_message',),
            'classes': ('collapse',)
        }),
        ('시간 정보', {
            'fields': ('requested_at', 'completed_at'),
            'classes': ('collapse',)
        }),
    )
    
    def has_change_permission(self, request, obj=None):
        # 추천 결과는 수정하지 못하도록 제한
        return False
