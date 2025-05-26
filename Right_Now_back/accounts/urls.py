from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

app_name = 'accounts'

urlpatterns = [
    # 인증 관련
    path('register/', views.register, name='register'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # 중복 체크
    path('check-username/', views.check_username_duplicate, name='check_username_duplicate'),
    path('check-email/', views.check_email_duplicate, name='check_email_duplicate'),
    
    # 사용자 프로필
    path('profile/', views.user_profile, name='user_profile'),
    path('profile/update/', views.update_profile, name='update_profile'),
    path('change-password/', views.change_password, name='change_password'),
    
    # 개별 프로필 필드 수정
    path('profile/age/', views.update_age, name='update_age'),
    path('profile/current-assets/', views.update_current_assets, name='update_current_assets'),
    path('profile/salary/', views.update_salary, name='update_salary'),
    path('profile/savings-type/', views.update_savings_type, name='update_savings_type'),
    path('profile/main-bank/', views.update_main_bank, name='update_main_bank'),
    
    # 은행 목록 조회
    path('banks/', views.bank_list, name='bank_list'),
    
    # Google 로그인
    path('google/login/', views.google_login, name='google_login'),
    path('google/callback/', views.google_callback, name='google_callback'),
    
    # 2단계 인증 관련 URL
    path('verify-email/', views.verify_email_code, name='verify_email_code'),
    path('resend-code/', views.resend_verification_code, name='resend_verification_code'),
] 