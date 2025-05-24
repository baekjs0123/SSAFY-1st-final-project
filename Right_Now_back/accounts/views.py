from django.shortcuts import render
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken
from django.contrib.auth import authenticate, get_user_model, login as auth_login
from .serializers import (
    UserRegistrationSerializer, 
    UserLoginSerializer, 
    ChangePasswordSerializer,
    UserProfileSerializer
)
import os
import urllib.parse
import requests

# Create your views here.

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """회원가입"""
    serializer = UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            'message': '회원가입이 완료되었습니다.',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
            },
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """로그인"""
    serializer = UserLoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data['user']
        refresh = RefreshToken.for_user(user)
        return Response({
            'message': f'{user.username}님 환영합니다!',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'age': user.age,
                'current_assets': user.current_assets,
                'salary': user.salary,
            },
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        }, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    """로그아웃"""
    try:
        refresh_token = request.data.get('refresh_token')
        if refresh_token:
            token = RefreshToken(refresh_token)
            token.blacklist()
        return Response({
            'message': '로그아웃되었습니다.'
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'error': '로그아웃 처리 중 오류가 발생했습니다.'
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_password(request):
    """비밀번호 변경"""
    serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        user = request.user
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        return Response({
            'message': '비밀번호가 성공적으로 변경되었습니다.'
        }, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_profile(request):
    """사용자 프로필 조회"""
    serializer = UserProfileSerializer(request.user)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_profile(request):
    """사용자 프로필 수정"""
    serializer = UserProfileSerializer(request.user, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response({
            'message': '프로필이 성공적으로 수정되었습니다.',
            'user': serializer.data
        }, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def google_login(request):
    client_id = os.getenv('GOOGLE_CLIENT_ID')
    redirect_uri = 'http://localhost:5173/accounts/google/callback/'
    scope = 'openid email profile'
    response_type = 'code'

    google_auth_url = (
        "https://accounts.google.com/o/oauth2/v2/auth?"
        + urllib.parse.urlencode(
            {
                'client_id': client_id,
                'redirect_uri': redirect_uri,
                'response_type': response_type,
                'scope': scope,
                'prompt': 'select_account',
            }
        )
    )
    
    return Response({'auth_url': google_auth_url})

@api_view(['GET'])
def google_callback(request):
    User = get_user_model()

    try:
        code = request.GET.get('code')
        if not code:
            return Response({'error': '인증 코드가 제공되지 않았습니다.'}, status=400)

        access_token = get_access_token(code)
        if not access_token:
            return Response({'error': '액세스 토큰을 받지 못했습니다.'}, status=400)

        email, given_name, family_name = get_user_info(access_token)
        if not email:
            return Response({'error': '사용자 정보를 가져오지 못했습니다.'}, status=400)

        # 이름 정보가 없는 경우 기본값 설정
        if not given_name:
            given_name = "사용자"
        if not family_name:
            family_name = ""

        # 사용자 생성 또는 업데이트
        try:
            # 기존 사용자 찾기 (중복이 있을 경우 첫 번째 사용자 사용)
            user = User.objects.filter(email=email).first()
            
            if user:
                # 기존 사용자의 경우 이름 업데이트
                user.first_name = given_name
                user.last_name = family_name
                user.is_active = True  # 계정 활성화 상태 유지
                user.save()
                created = False
            else:
                # 새 사용자 생성
                user = User.objects.create_user(
                    username=email,
                    email=email,
                    first_name=given_name,
                    last_name=family_name,
                    is_active=True,
                    password=User.objects.make_random_password()  # 랜덤 비밀번호 설정
                )
                created = True

            # JWT 토큰 생성
            refresh = RefreshToken.for_user(user)
            
            # 환영 메시지 생성 (성이 있는 경우만 조합)
            if user.last_name and user.last_name.strip():
                welcome_message = f'{user.last_name}{user.first_name}님 환영합니다!'
            else:
                welcome_message = f'{user.first_name}님 환영합니다!'
            
            return Response({
                'message': welcome_message,
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'age': getattr(user, 'age', None),
                    'current_assets': getattr(user, 'current_assets', None),
                    'salary': getattr(user, 'salary', None),
                },
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                }
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'error': f'사용자 생성/업데이트 중 오류 발생: {str(e)}'}, status=500)

    except Exception as e:
        return Response({'error': f'Google 로그인 처리 중 오류 발생: {str(e)}'}, status=500)

def get_access_token(code):
    token_url = 'https://oauth2.googleapis.com/token'
    data = {
        'code': code,
        'client_id': os.getenv('GOOGLE_CLIENT_ID'),
        'client_secret': os.getenv('GOOGLE_CLIENT_SECRET'),
        'redirect_uri': "http://localhost:5173/accounts/google/callback/",
        'grant_type': 'authorization_code',
    }
    response = requests.post(token_url, data=data)
    token_data = response.json()
    return token_data.get('access_token')

def get_user_info(access_token):
    userinfo_url = 'https://www.googleapis.com/oauth2/v2/userinfo'
    userinfo_response = requests.get(
        userinfo_url,
        headers={'Authorization': f'Bearer {access_token}'}
    )
    userinfo = userinfo_response.json()
    email = userinfo.get('email')
    given_name = userinfo.get('given_name')  # 이름 (first name)
    family_name = userinfo.get('family_name')  # 성 (last name)
    
    if not email:
        raise ValueError('Failed to get user info from Google')
    
    return email, given_name, family_name
