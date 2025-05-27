from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models
from django.utils import timezone


class CustomUserManager(UserManager):
    """커스텀 사용자 매니저"""
    
    def create_user(self, username, email=None, password=None, **extra_fields):
        """일반 사용자 생성"""
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        
        # None 값들을 적절히 처리
        if 'age' in extra_fields and extra_fields['age'] == '':
            extra_fields['age'] = None
        if 'current_assets' in extra_fields and extra_fields['current_assets'] == '':
            extra_fields['current_assets'] = None
        if 'salary' in extra_fields and extra_fields['salary'] == '':
            extra_fields['salary'] = None
            
        return self._create_user(username, email, password, **extra_fields)


class CustomUser(AbstractUser):
    """회원 사용자 모델 확장"""
    age = models.PositiveIntegerField("나이", null=True, blank=True)
    current_assets = models.BigIntegerField("현재 자산", null=True, blank=True)
    salary = models.BigIntegerField("연봉", null=True, blank=True)
    
    # 저축성향 선택지
    SAVINGS_TYPE_CHOICES = [
        ('frugal', '알뜰형'),
        ('challenge', '도전형'),
        ('steady', '성실형'),
    ]
    
    savings_type = models.CharField(
        "저축성향", 
        max_length=20, 
        choices=SAVINGS_TYPE_CHOICES, 
        null=True, 
        blank=True
    )
    main_bank = models.CharField("주거래 은행", max_length=100, null=True, blank=True)
    
    # 2단계 인증 관련 필드
    email_verification_enabled = models.BooleanField("이메일 2단계 인증 활성화", default=True)
    verification_code = models.CharField("인증 코드", max_length=6, blank=True, null=True)
    verification_code_created_at = models.DateTimeField("인증 코드 생성 시간", blank=True, null=True)
    is_temp_authenticated = models.BooleanField("임시 인증 상태", default=False)
    
    objects = CustomUserManager()

    def __str__(self):
        return self.username
    
    def generate_verification_code(self):
        """6자리 인증 코드 생성"""
        import random
        self.verification_code = ''.join([str(random.randint(0, 9)) for _ in range(6)])
        self.verification_code_created_at = timezone.now()
        self.save()
        return self.verification_code
    
    def is_verification_code_valid(self, code):
        """인증 코드 유효성 검사 (5분 유효)"""
        if not self.verification_code or not self.verification_code_created_at:
            return False
        
        if self.verification_code != code:
            return False
        
        # 5분 경과 확인
        time_diff = timezone.now() - self.verification_code_created_at
        if time_diff.total_seconds() > 300:  # 5분 = 300초
            # 만료된 경우 자동으로 정리
            self.clear_verification_code()
            return False
        
        return True
    
    def is_verification_code_expired(self):
        """인증 코드 만료 여부 확인"""
        if not self.verification_code_created_at:
            return True
        
        time_diff = timezone.now() - self.verification_code_created_at
        return time_diff.total_seconds() > 300  # 5분 = 300초
    
    def auto_clear_expired_verification(self):
        """만료된 인증 코드 자동 정리"""
        if self.is_verification_code_expired():
            self.clear_verification_code()
            return True
        return False
    
    def clear_verification_code(self):
        """인증 코드 초기화"""
        self.verification_code = None
        self.verification_code_created_at = None
        self.is_temp_authenticated = False
        self.save()


class Subscription(models.Model):
    """구독형 서비스 가입 내역"""
    STATUS_CHOICES = [
        ('active', '구독 중'),
        ('cancelled', '구독 취소'),
    ]

    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name="subscriptions",
        verbose_name="회원"
    )
    start_date = models.DateField("시작일")
    end_date = models.DateField("종료일")
    status = models.CharField("상태", max_length=10, choices=STATUS_CHOICES, default='active')

    class Meta:
        verbose_name = "구독 내역"
        verbose_name_plural = "구독 내역 목록"

    def __str__(self):
        return f"{self.user.username} - {self.get_status_display()}"
