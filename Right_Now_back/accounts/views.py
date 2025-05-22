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
from .models import EmailVerification
from .serializers import (
    EmailVerificationSerializer, 
    CustomUserSerializer,
    CustomTokenObtainPairSerializer
)

User = get_user_model()

class CustomTokenObtainPairView(TokenObtainPairView):
    """JWT 토큰 발급 뷰"""
    serializer_class = CustomTokenObtainPairSerializer
    
    def post(self, request, *args, **kwargs):
        # 기본 인증 처리
        response = super().post(request, *args, **kwargs)
        
        # 추가 인증 단계가 필요함을 알림
        if response.status_code == 200:
            user = User.objects.get(username=request.data.get('username'))
            
            # 인증 코드 생성 및 이메일 발송
            verification = EmailVerification.generate_code(user)
            
            subject = '[Right Now Finance] 로그인 인증 코드'
            message = f"""안녕하세요, {user.username}님!

로그인을 완료하기 위한 인증 코드는 다음과 같습니다:
{verification.code}

이 코드는 10분 후에 만료됩니다.
본인이 요청하지 않은 경우 이 메일을 무시하세요.

감사합니다,
Right Now Finance 팀"""
            
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [user.email]
            )
            
            # 응답 수정하여 인증 단계 필요함을 알림
            response.data['requires_verification'] = True
            response.data['user_email'] = user.email
            
        return response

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