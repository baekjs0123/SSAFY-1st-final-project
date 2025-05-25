from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'stock_recommendations'

urlpatterns = [
    # 구독 관련
    path('subscription/status/', views.SubscriptionStatusView.as_view(), name='subscription_status'),
    path('subscription/', views.UserSubscriptionView.as_view(), name='user_subscription'),
    
    # 주식 검색 및 데이터
    path('search/', views.StockSearchView.as_view(), name='stock_search'),
    path('quote/<str:symbol>/', views.StockQuoteView.as_view(), name='stock_quote'),
    path('candles/<str:symbol>/', views.StockCandlesView.as_view(), name='stock_candles'),
    
    # 주식 추천
    path('recommendations/', views.StockRecommendationView.as_view(), name='stock_recommendations'),
    
    # 관리자 기능
    path('admin/sync-symbols/', views.sync_symbols, name='sync_symbols'),
    
    # 헬스체크
    path('health/', views.health_check, name='health_check'),
] 