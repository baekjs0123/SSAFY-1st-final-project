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
from .utils import send_verification_email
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
def check_username_duplicate(request):
    """아이디 중복 확인"""
    User = get_user_model()
    username = request.data.get('username')
    
    if not username:
        return Response({
            'error': '아이디를 입력해주세요.'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # 아이디 중복 확인
    is_duplicate = User.objects.filter(username=username).exists()
    
    if is_duplicate:
        return Response({
            'available': False,
            'message': '이미 사용 중인 아이디입니다.'
        }, status=status.HTTP_200_OK)
    else:
        return Response({
            'available': True,
            'message': '사용 가능한 아이디입니다.'
        }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([AllowAny])
def check_email_duplicate(request):
    """이메일 중복 확인"""
    User = get_user_model()
    email = request.data.get('email')
    
    if not email:
        return Response({
            'error': '이메일을 입력해주세요.'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # 이메일 중복 확인
    is_duplicate = User.objects.filter(email=email).exists()
    
    if is_duplicate:
        return Response({
            'available': False,
            'message': '이미 사용 중인 이메일입니다.'
        }, status=status.HTTP_200_OK)
    else:
        return Response({
            'available': True,
            'message': '사용 가능한 이메일입니다.'
        }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """1단계 로그인 - 이메일 인증 코드 발송"""
    serializer = UserLoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data['user']
        
        # 이메일 2단계 인증이 활성화된 경우
        if user.email_verification_enabled and user.email:
            # 인증 코드 생성 및 이메일 발송
            verification_code = user.generate_verification_code()
            user.is_temp_authenticated = True
            user.save()
            
            # 이메일 발송
            email_sent = send_verification_email(user, verification_code)
            
            if email_sent:
                return Response({
                    'message': f'{user.email}로 인증 코드를 발송했습니다.',
                    'requires_verification': True,
                    'user_id': user.id,
                    'email': user.email
                }, status=status.HTTP_200_OK)
            else:
                return Response({
                    'error': '인증 이메일 발송에 실패했습니다. 다시 시도해주세요.'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # 2단계 인증이 비활성화된 경우 바로 로그인
        else:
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
@permission_classes([AllowAny])
def verify_email_code(request):
    """2단계 인증 - 이메일 인증 코드 확인"""
    User = get_user_model()
    
    user_id = request.data.get('user_id')
    verification_code = request.data.get('verification_code')
    
    if not user_id or not verification_code:
        return Response({
            'error': '사용자 ID와 인증 코드가 필요합니다.'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        user = User.objects.get(id=user_id, is_temp_authenticated=True)
    except User.DoesNotExist:
        return Response({
            'error': '유효하지 않은 인증 요청입니다.'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # 만료된 인증 코드 자동 정리
    if user.auto_clear_expired_verification():
        return Response({
            'error': '인증 코드가 만료되었습니다. 새로운 인증 코드를 요청해주세요.'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # 인증 코드 확인
    if user.is_verification_code_valid(verification_code):
        # 인증 성공 - JWT 토큰 발급
        user.clear_verification_code()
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
    else:
        return Response({
            'error': '인증 코드가 잘못되었거나 만료되었습니다.'
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def resend_verification_code(request):
    """인증 코드 재발송"""
    User = get_user_model()
    
    user_id = request.data.get('user_id')
    
    if not user_id:
        return Response({
            'error': '사용자 ID가 필요합니다.'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        user = User.objects.get(id=user_id, is_temp_authenticated=True)
    except User.DoesNotExist:
        return Response({
            'error': '유효하지 않은 요청입니다.'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # 새로운 인증 코드 생성 및 발송
    verification_code = user.generate_verification_code()
    email_sent = send_verification_email(user, verification_code)
    
    if email_sent:
        return Response({
            'message': '인증 코드를 다시 발송했습니다.'
        }, status=status.HTTP_200_OK)
    else:
        return Response({
            'error': '인증 코드 재발송에 실패했습니다.'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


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
    user = request.user
    
    # 구글 로그인 사용자인지 확인 (username이 email과 동일하거나 email 앞부분인 경우)
    is_google_user = False
    if user.email:
        if user.email.endswith('@gmail.com'):
            expected_username = user.email.replace('@gmail.com', '')
        else:
            expected_username = user.email.split('@')[0]
        
        # 소셜 로그인으로 생성된 계정인지 확인
        is_google_user = (
            user.username == user.email or  # 이전 방식 (이메일 전체)
            user.username == expected_username or    # 새 방식 (이메일 앞부분)
            user.username.startswith(expected_username)  # 중복 처리된 경우
        )
    
    # 구글 로그인 사용자의 경우 비밀번호 변경 제한
    if is_google_user:
        return Response({
            'error': '구글로 로그인하여 비밀번호 변경이 불가능합니다.'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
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


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def update_age(request):
    """나이 수정"""
    age = request.data.get('age')
    if age is not None:
        try:
            age = int(age)
            if age < 0 or age > 200:
                return Response({
                    'error': '나이는 0세 이상 200세 이하여야 합니다.'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            request.user.age = age
            request.user.save()
            
            return Response({
                'message': '나이가 성공적으로 수정되었습니다.',
                'age': age
            }, status=status.HTTP_200_OK)
        except ValueError:
            return Response({
                'error': '올바른 나이를 입력해주세요.'
            }, status=status.HTTP_400_BAD_REQUEST)
    else:
        return Response({
            'error': '나이 정보가 필요합니다.'
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def update_current_assets(request):
    """현재 자산 수정"""
    current_assets = request.data.get('current_assets')
    if current_assets is not None:
        try:
            current_assets = int(current_assets)
            if current_assets < 0:
                return Response({
                    'error': '현재 자산은 0 이상이어야 합니다.'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            request.user.current_assets = current_assets
            request.user.save()
            
            return Response({
                'message': '현재 자산이 성공적으로 수정되었습니다.',
                'current_assets': current_assets
            }, status=status.HTTP_200_OK)
        except ValueError:
            return Response({
                'error': '올바른 자산 금액을 입력해주세요.'
            }, status=status.HTTP_400_BAD_REQUEST)
    else:
        return Response({
            'error': '자산 정보가 필요합니다.'
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def update_salary(request):
    """연봉 수정"""
    salary = request.data.get('salary')
    if salary is not None:
        try:
            salary = int(salary)
            if salary < 0:
                return Response({
                    'error': '연봉은 0 이상이어야 합니다.'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            request.user.salary = salary
            request.user.save()
            
            return Response({
                'message': '연봉이 성공적으로 수정되었습니다.',
                'salary': salary
            }, status=status.HTTP_200_OK)
        except ValueError:
            return Response({
                'error': '올바른 연봉을 입력해주세요.'
            }, status=status.HTTP_400_BAD_REQUEST)
    else:
        return Response({
            'error': '연봉 정보가 필요합니다.'
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def update_savings_type(request):
    """저축성향 수정"""
    savings_type = request.data.get('savings_type')
    valid_choices = ['frugal', 'challenge', 'steady']
    
    if savings_type in valid_choices:
        request.user.savings_type = savings_type
        request.user.save()
        
        return Response({
            'message': '저축성향이 성공적으로 수정되었습니다.',
            'savings_type': savings_type,
            'savings_type_display': request.user.get_savings_type_display()
        }, status=status.HTTP_200_OK)
    else:
        return Response({
            'error': '올바른 저축성향을 선택해주세요.'
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def update_main_bank(request):
    """주거래 은행 수정"""
    main_bank = request.data.get('main_bank')
    if main_bank:
        request.user.main_bank = main_bank
        request.user.save()
        
        return Response({
            'message': '주거래 은행이 성공적으로 수정되었습니다.',
            'main_bank': main_bank
        }, status=status.HTTP_200_OK)
    else:
        return Response({
            'error': '은행 정보가 필요합니다.'
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([AllowAny])
def bank_list(request):
    """은행 목록 조회"""
    banks = [
        '국민은행', 'KEB하나은행', '신한은행', '우리은행', 'SC제일은행',
        '한국씨티은행', '대구은행', '부산은행', '광주은행', '제주은행',
        '전북은행', '경남은행', '중소기업은행', '한국산업은행', '국민은행',
        '농협은행', '수협은행', '신협', '우체국예금보험', '새마을금고',
        '저축은행', '카카오뱅크', '케이뱅크', '토스뱅크'
    ]
    
    return Response({
        'banks': sorted(set(banks))  # 중복 제거 및 정렬
    }, status=status.HTTP_200_OK)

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
            existing_user = User.objects.filter(email=email).first()
            
            if existing_user:
                # 기존 사용자가 일반 회원가입으로 생성된 경우 (소셜 로그인이 아닌 경우)
                # username이 email과 다르면 일반 회원가입으로 생성된 계정으로 간주
                if existing_user.username != existing_user.email:
                    return Response({
                        'error': '이메일이 이미 사용 중입니다. 일반 로그인을 이용해주세요.'
                    }, status=status.HTTP_400_BAD_REQUEST)
                
                # 소셜 로그인으로 생성된 기존 사용자의 경우 이름 업데이트
                existing_user.first_name = given_name
                existing_user.last_name = family_name
                existing_user.is_active = True  # 계정 활성화 상태 유지
                existing_user.save()
                user = existing_user
                created = False
            else:
                # 새 사용자 생성 (소셜 로그인용)
                user = User.objects.create_user(
                    username=email,  # 소셜 로그인의 경우 username을 email과 동일하게 설정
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

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def check_user_subscriptions(request):
    """회원탈퇴 전 가입한 상품 확인"""
    user = request.user
    
    # finance 앱의 UserSubscription 모델에서 사용자가 가입한 상품 조회
    from finance.models import UserSubscription
    
    subscriptions = UserSubscription.objects.filter(user=user)
    
    if subscriptions.exists():
        # 가입한 상품이 있는 경우
        subscription_list = []
        for subscription in subscriptions:
            subscription_list.append({
                'id': subscription.id,
                'product_type': subscription.get_product_type_display(),
                'product_name': subscription.product_name,
                'bank_name': subscription.bank_name,
                'subscribed_at': subscription.subscribed_at.strftime('%Y-%m-%d'),
            })
        
        return Response({
            'has_subscriptions': True,
            'message': '가입한 금융상품이 있어 회원탈퇴가 불가능합니다. 먼저 가입한 상품을 해지해주세요.',
            'subscriptions': subscription_list
        }, status=status.HTTP_200_OK)
    else:
        # 가입한 상품이 없는 경우
        return Response({
            'has_subscriptions': False,
            'message': '회원탈퇴가 가능합니다.'
        }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def request_withdrawal_verification(request):
    """회원탈퇴 인증 코드 요청"""
    user = request.user
    
    # 가입한 상품이 있는지 다시 한번 확인
    from finance.models import UserSubscription
    if UserSubscription.objects.filter(user=user).exists():
        return Response({
            'error': '가입한 금융상품이 있어 회원탈퇴가 불가능합니다.'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # 이메일이 없는 경우
    if not user.email:
        return Response({
            'error': '등록된 이메일이 없어 인증을 진행할 수 없습니다.'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # 인증 코드 생성 및 이메일 발송
    verification_code = user.generate_verification_code()
    user.is_temp_authenticated = True
    user.save()
    
    # 이메일 발송
    email_sent = send_verification_email(user, verification_code, is_withdrawal=True)
    
    if email_sent:
        return Response({
            'message': f'{user.email}로 회원탈퇴 인증 코드를 발송했습니다.',
            'email': user.email
        }, status=status.HTTP_200_OK)
    else:
        return Response({
            'error': '인증 이메일 발송에 실패했습니다. 다시 시도해주세요.'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def verify_withdrawal_code(request):
    """회원탈퇴 인증 코드 확인 및 탈퇴 처리"""
    user = request.user
    verification_code = request.data.get('verification_code')
    
    if not verification_code:
        return Response({
            'error': '인증 코드가 필요합니다.'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # 만료된 인증 코드 자동 정리
    if user.auto_clear_expired_verification():
        return Response({
            'error': '인증 코드가 만료되었습니다. 새로운 인증 코드를 요청해주세요.'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # 인증 코드 확인
    if not user.is_verification_code_valid(verification_code):
        return Response({
            'error': '인증 코드가 잘못되었거나 만료되었습니다.'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # 가입한 상품이 있는지 최종 확인
    from finance.models import UserSubscription
    if UserSubscription.objects.filter(user=user).exists():
        return Response({
            'error': '가입한 금융상품이 있어 회원탈퇴가 불가능합니다.'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # 사용자의 모든 토큰 무효화
        from rest_framework_simplejwt.token_blacklist.models import OutstandingToken
        outstanding_tokens = OutstandingToken.objects.filter(user=user)
        for outstanding_token in outstanding_tokens:
            try:
                BlacklistedToken.objects.get_or_create(token=outstanding_token)
            except:
                pass
        
        # 사용자 계정 삭제
        username = user.username
        user.delete()
        
        return Response({
            'message': f'{username}님의 계정이 성공적으로 삭제되었습니다.'
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'error': '회원탈퇴 처리 중 오류가 발생했습니다.'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def check_verification_status(request):
    """인증 상태 확인 (만료 체크 포함)"""
    user = request.user
    
    # 만료된 인증 코드 자동 정리
    if user.auto_clear_expired_verification():
        return Response({
            'expired': True,
            'message': '인증 코드가 만료되었습니다.'
        }, status=status.HTTP_200_OK)
    
    # 인증 코드가 있는지 확인
    if user.verification_code and user.verification_code_created_at:
        # 남은 시간 계산
        from django.utils import timezone
        time_diff = timezone.now() - user.verification_code_created_at
        remaining_seconds = max(0, 300 - int(time_diff.total_seconds()))
        
        return Response({
            'expired': False,
            'has_code': True,
            'remaining_seconds': remaining_seconds,
            'message': f'인증 코드가 활성화되어 있습니다. 남은 시간: {remaining_seconds}초'
        }, status=status.HTTP_200_OK)
    else:
        return Response({
            'expired': False,
            'has_code': False,
            'message': '활성화된 인증 코드가 없습니다.'
        }, status=status.HTTP_200_OK)
