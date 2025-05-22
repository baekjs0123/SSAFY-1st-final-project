from rest_framework import serializers
from django.contrib.auth import get_user_model
from dj_rest_auth.serializers import UserDetailsSerializer
from dj_rest_auth.registration.serializers import RegisterSerializer
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import EmailVerification

User = get_user_model()

class CustomUserSerializer(UserDetailsSerializer):
    """dj-rest-auth와 함께 사용할 사용자 정보 시리얼라이저"""
    enrolled_products_list = serializers.SerializerMethodField()
    
    class Meta(UserDetailsSerializer.Meta):
        model = User
        fields = UserDetailsSerializer.Meta.fields + (
            'age', 'current_assets', 'salary', 'enrolled_products', 
            'enrolled_products_list'
        )
        read_only_fields = ('email',)
    
    def get_enrolled_products_list(self, obj):
        """enrolled_products 문자열을 리스트로 변환"""
        return obj.get_enrolled_products()

class CustomRegisterSerializer(RegisterSerializer):
    """추가 필드를 포함한 회원가입 시리얼라이저"""
    age = serializers.IntegerField(required=False, allow_null=True)
    current_assets = serializers.DecimalField(
        max_digits=15, decimal_places=2, required=False, allow_null=True
    )
    salary = serializers.DecimalField(
        max_digits=15, decimal_places=2, required=False, allow_null=True
    )
    
    def custom_signup(self, request, user):
        user.age = self.validated_data.get('age', None)
        user.current_assets = self.validated_data.get('current_assets', None)
        user.salary = self.validated_data.get('salary', None)
        user.save()

class EmailVerificationSerializer(serializers.Serializer):
    """이메일 인증 코드 검증용 시리얼라이저"""
    email = serializers.EmailField()
    code = serializers.CharField(min_length=6, max_length=6)

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """JWT 토큰에 추가 정보를 담기 위한 시리얼라이저"""
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        # 토큰에 추가 정보 저장
        token['username'] = user.username
        token['email'] = user.email
        token['is_verified'] = False  # 기본적으로 미인증 상태
        return token