from django.shortcuts import render
from django.contrib.auth import get_user_model
from django.conf import settings
from django.core.mail import send_mail
from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from allauth.socialaccount.providers.google.views import GoogleOAuth2Adapter
from allauth.socialaccount.providers.oauth2.client import OAuth2Client
from dj_rest_auth.registration.views import SocialLoginView

from .models import EmailVerification
from .serializers import (
    EmailVerificationSerializer, 
    CustomUserSerializer,
    CustomTokenObtainPairSerializer
)





class GoogleLoginCallbackView(APIView):
    def post(self, request):
        code = request.data.get('code')
        redirect_uri = request.data.get('redirect_uri')

        if not code:
            return Response(
                {"error": "Authorization code is required"}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            adapter = GoogleOAuth2Adapter()
            provider = adapter.get_provider()
            token = provider.get_token(code, redirect_uri)
            
            # 구글에서 사용자 정보 가져오기
            profile_data = provider.get_profile_data(token)
            email = profile_data.get('email')
            
            if not email:
                return Response(
                    {"error": "Email not provided"}, 
                    status=status.HTTP_400_BAD_REQUEST
                )

            # 사용자 생성 또는 가져오기
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    'username': email,
                    'is_active': True
                }
            )

            # JWT 토큰 발급
            refresh = RefreshToken.for_user(user)
            
            return Response({
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'user_email': user.email
            })

        except Exception as e:
            print(f"Google login error: {str(e)}")  # 디버깅용
            return Response(
                {"error": str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )
















class VerifyEmailCodeView(APIView):
    """이메일로 발송된 인증 코드 확인"""
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = EmailVerificationSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        email = serializer.validated_data['email']
        code = serializer.validated_data['code']
        
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response(
                {"error": "해당 이메일로 등록된 사용자가 없습니다."}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 최근 인증 코드 확인
        try:
            verification = EmailVerification.objects.filter(
                user=user, is_verified=False
            ).latest('created_at')
        except EmailVerification.DoesNotExist:
            return Response(
                {"error": "유효한 인증 코드가 없습니다."}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 코드 검증
        if not verification.is_valid() or verification.code != code:
            return Response(
                {"error": "잘못되었거나 만료된 인증 코드입니다."}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 인증 완료
        verification.is_verified = True
        verification.save()
        
        # 새 토큰 발급 (인증 완료 상태)
        refresh = RefreshToken.for_user(user)
        refresh['is_verified'] = True
        
        return Response({
            "refresh": str(refresh),
            "access": str(refresh.access_token),
            "user": CustomUserSerializer(user).data
        })

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def logout_view(request):
    """JWT 토큰 무효화 로그아웃"""
    try:
        refresh_token = request.data.get('refresh')
        if not refresh_token:
            return Response({"error": "Refresh 토큰이 필요합니다."}, status=status.HTTP_400_BAD_REQUEST)
            
        token = RefreshToken(refresh_token)
        token.blacklist()  # 토큰 블랙리스트 처리
        
        return Response({"message": "성공적으로 로그아웃되었습니다."}, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    
    


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def test_auth(request):
    return Response({
        "message": "인증 성공",
        "user": request.user.username
    })
    



User = get_user_model()

class GoogleLoginCallbackView(APIView):
    def post(self, request):
        code = request.data.get('code')
        redirect_uri = request.data.get('redirect_uri')

        if not code:
            return Response(
                {"error": "Authorization code is required"}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            adapter = GoogleOAuth2Adapter()
            provider = adapter.get_provider()
            token = provider.get_token(code, redirect_uri)
            
            # 구글에서 사용자 정보 가져오기
            profile_data = provider.get_profile_data(token)
            email = profile_data.get('email')
            
            if not email:
                return Response(
                    {"error": "Email not provided"}, 
                    status=status.HTTP_400_BAD_REQUEST
                )

            # 사용자 생성 또는 가져오기
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    'username': email,
                    'is_active': True
                }
            )

            # JWT 토큰 발급
            refresh = RefreshToken.for_user(user)
            
            return Response({
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'user_email': user.email
            })

        except Exception as e:
            print(f"Google login error: {str(e)}")  # 디버깅용
            return Response(
                {"error": str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )