from django.urls import path, include
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    CustomTokenObtainPairView,
    VerifyEmailCodeView,
    logout_view
)

urlpatterns = [
    # 기본 인증 관련 URL
    path('', include('dj_rest_auth.urls')),
    path('registration/', include('dj_rest_auth.registration.urls')),
    
    # JWT 관련
    path('token/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # 이메일 인증
    path('verify-code/', VerifyEmailCodeView.as_view(), name='verify_code'),
    
    # 로그아웃
    path('logout/', logout_view, name='logout'),
    
    # 소셜 로그인
    path('google/', include('allauth.socialaccount.urls')),
]