from rest_framework import permissions
from rest_framework.exceptions import PermissionDenied
from .models import UserSubscription


class IsSubscribedUser(permissions.BasePermission):
    """구독한 사용자만 접근 가능"""
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        try:
            subscription = UserSubscription.objects.get(user=request.user)
            
            # 구독이 유효한지 확인
            if not subscription.is_subscription_valid():
                raise PermissionDenied({
                    'error': 'subscription_expired',
                    'message': '구독이 만료되었습니다. 구독을 갱신해주세요.',
                    'subscription_status': {
                        'is_active': subscription.is_active,
                        'end_date': subscription.end_date
                    }
                })
            
            # API 호출 제한 확인 (읽기 전용 요청은 제한하지 않음)
            if request.method in ['POST', 'PUT', 'PATCH']:
                if not subscription.can_make_api_call():
                    raise PermissionDenied({
                        'error': 'api_limit_exceeded',
                        'message': f'월간 API 호출 한도({subscription.api_calls_limit}회)를 초과했습니다.',
                        'subscription_status': {
                            'api_calls_count': subscription.api_calls_count,
                            'api_calls_limit': subscription.api_calls_limit,
                            'calls_remaining': subscription.api_calls_limit - subscription.api_calls_count
                        }
                    })
            
            return True
            
        except UserSubscription.DoesNotExist:
            raise PermissionDenied({
                'error': 'no_subscription',
                'message': '주식 추천 서비스 구독이 필요합니다.',
                'available_plans': [
                    {
                        'type': 'basic',
                        'api_calls_limit': 100,
                        'price': '월 9,900원'
                    },
                    {
                        'type': 'premium',
                        'api_calls_limit': 500,
                        'price': '월 29,900원'
                    },
                    {
                        'type': 'enterprise',
                        'api_calls_limit': 2000,
                        'price': '월 99,900원'
                    }
                ]
            })


class CanMakeAPICall(permissions.BasePermission):
    """API 호출이 가능한 사용자만 접근 가능 (API 호출 횟수 증가)"""
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        try:
            subscription = UserSubscription.objects.get(user=request.user)
            
            if not subscription.can_make_api_call():
                raise PermissionDenied({
                    'error': 'api_limit_exceeded',
                    'message': f'월간 API 호출 한도({subscription.api_calls_limit}회)를 초과했습니다.',
                    'subscription_status': {
                        'api_calls_count': subscription.api_calls_count,
                        'api_calls_limit': subscription.api_calls_limit,
                        'calls_remaining': 0
                    }
                })
            
            # API 호출 횟수 증가
            subscription.increment_api_calls()
            return True
            
        except UserSubscription.DoesNotExist:
            raise PermissionDenied({
                'error': 'no_subscription',
                'message': '주식 추천 서비스 구독이 필요합니다.'
            })


class IsOwnerOrReadOnly(permissions.BasePermission):
    """소유자만 수정 가능, 읽기는 모든 인증된 사용자 가능"""
    
    def has_object_permission(self, request, view, obj):
        # 읽기 권한은 모든 인증된 사용자에게 허용
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # 쓰기 권한은 소유자에게만 허용
        return obj.user == request.user


class SubscriptionTypePermission(permissions.BasePermission):
    """구독 타입별 기능 제한"""
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        try:
            subscription = UserSubscription.objects.get(user=request.user)
            
            # 뷰에서 요구하는 최소 구독 타입이 있는지 확인
            required_subscription = getattr(view, 'required_subscription_type', 'basic')
            
            subscription_hierarchy = {
                'basic': 1,
                'premium': 2,
                'enterprise': 3
            }
            
            user_level = subscription_hierarchy.get(subscription.subscription_type, 0)
            required_level = subscription_hierarchy.get(required_subscription, 1)
            
            if user_level < required_level:
                raise PermissionDenied({
                    'error': 'insufficient_subscription',
                    'message': f'이 기능을 사용하려면 {required_subscription} 구독이 필요합니다.',
                    'current_subscription': subscription.subscription_type,
                    'required_subscription': required_subscription
                })
            
            return True
            
        except UserSubscription.DoesNotExist:
            raise PermissionDenied({
                'error': 'no_subscription',
                'message': '주식 추천 서비스 구독이 필요합니다.'
            }) 