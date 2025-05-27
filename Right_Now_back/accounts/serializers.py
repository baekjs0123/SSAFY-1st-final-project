from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from .models import CustomUser


class UserRegistrationSerializer(serializers.ModelSerializer):
    """회원가입 시리얼라이저"""
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True, required=False)
    current_assets = serializers.IntegerField(required=False, allow_null=True)
    salary = serializers.IntegerField(required=False, allow_null=True)

    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'password', 'password_confirm', 'age', 'current_assets', 'salary')

    def validate_current_assets(self, value):
        """current_assets 필드 검증"""
        if value is not None and value < 0:
            raise serializers.ValidationError("현재 자산은 0 이상이어야 합니다.")
        return value

    def validate_salary(self, value):
        """salary 필드 검증"""
        if value is not None and value < 0:
            raise serializers.ValidationError("연봉은 0 이상이어야 합니다.")
        return value

    def validate_age(self, value):
        """age 필드 검증"""
        if value is not None and (value < 0 or value > 200):
            raise serializers.ValidationError("나이는 0세 이상 200세 이하여야 합니다.")
        return value

    def validate_username(self, value):
        """username 필드 검증"""
        if '@' in value:
            raise serializers.ValidationError("아이디에는 '@' 기호를 사용할 수 없습니다.")
        return value

    def validate(self, attrs):
        if 'password_confirm' in attrs and attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("비밀번호가 일치하지 않습니다.")
        return attrs

    def create(self, validated_data):
        # password_confirm 제거
        validated_data.pop('password_confirm', None)
        
        # None이 아닌 빈 값들을 None으로 변환
        if 'current_assets' in validated_data and validated_data['current_assets'] == '':
            validated_data['current_assets'] = None
        if 'salary' in validated_data and validated_data['salary'] == '':
            validated_data['salary'] = None
        if 'age' in validated_data and validated_data['age'] == '':
            validated_data['age'] = None
            
        try:
            user = CustomUser.objects.create_user(**validated_data)
            return user
        except Exception as e:
            raise serializers.ValidationError(f"사용자 생성 중 오류가 발생했습니다: {str(e)}")


class UserLoginSerializer(serializers.Serializer):
    """로그인 시리얼라이저"""
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')

        if username and password:
            user = authenticate(username=username, password=password)
            if not user:
                raise serializers.ValidationError('잘못된 사용자명 또는 비밀번호입니다.')
            if not user.is_active:
                raise serializers.ValidationError('비활성화된 계정입니다.')
            attrs['user'] = user
            return attrs
        else:
            raise serializers.ValidationError('사용자명과 비밀번호를 모두 입력해주세요.')


class ChangePasswordSerializer(serializers.Serializer):
    """비밀번호 변경 시리얼라이저"""
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, validators=[validate_password])
    new_password_confirm = serializers.CharField(write_only=True)

    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError("새 비밀번호가 일치하지 않습니다.")
        return attrs

    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("현재 비밀번호가 올바르지 않습니다.")
        return value


class UserProfileSerializer(serializers.ModelSerializer):
    """사용자 프로필 시리얼라이저"""
    savings_type_display = serializers.CharField(source='get_savings_type_display', read_only=True)
    
    class Meta:
        model = CustomUser
        fields = (
            'id', 'username', 'email', 'first_name', 'last_name', 
            'age', 'current_assets', 'salary', 'savings_type', 'savings_type_display', 
            'main_bank', 'date_joined'
        )
        read_only_fields = ('id', 'username', 'date_joined')
        
    def validate_current_assets(self, value):
        """current_assets 필드 검증"""
        if value is not None and value < 0:
            raise serializers.ValidationError("현재 자산은 0 이상이어야 합니다.")
        return value

    def validate_salary(self, value):
        """salary 필드 검증"""
        if value is not None and value < 0:
            raise serializers.ValidationError("연봉은 0 이상이어야 합니다.")
        return value

    def validate_age(self, value):
        """age 필드 검증"""
        if value is not None and (value < 0 or value > 200):
            raise serializers.ValidationError("나이는 0세 이상 200세 이하여야 합니다.")
        return value 