from django.urls import path, include
from . import views

urlpatterns = [
    path('login/', views.CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('google/callback/', views.GoogleLoginCallbackView.as_view(), name='google_callback'),
    path('google/', include('allauth.socialaccount.urls')),
    path('verify-code/', views.VerifyEmailCodeView.as_view(), name='verify_code'),
]