from django.urls import path
from . import views

app_name = 'content'

urlpatterns = [
    # 나중에 볼 동영상 관련 API
    path('saved-videos/', views.SavedVideoListCreateView.as_view(), name='saved_videos'),
    path('saved-videos/<int:pk>/', views.SavedVideoDeleteView.as_view(), name='saved_video_delete'),
    
    # 채널 구독 관련 API
    path('channel-subscriptions/', views.ChannelSubscriptionListCreateView.as_view(), name='channel_subscriptions'),
    path('channel-subscriptions/<int:pk>/', views.ChannelSubscriptionDeleteView.as_view(), name='channel_subscription_delete'),
    
    # 유튜브 영상 검색 API
    path('search-youtube/', views.SearchYouTubeView.as_view(), name='search_youtube'),
] 