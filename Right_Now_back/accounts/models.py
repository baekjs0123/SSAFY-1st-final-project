from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models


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
    
    def create_superuser(self, username, email=None, password=None, **extra_fields):
        """슈퍼유저 생성"""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
            
        return self.create_user(username, email, password, **extra_fields)


class CustomUser(AbstractUser):
    """회원 사용자 모델 확장"""
    age = models.PositiveIntegerField("나이", null=True, blank=True)
    current_assets = models.BigIntegerField("현재 자산", null=True, blank=True)
    salary = models.BigIntegerField("연봉", null=True, blank=True)
    
    objects = CustomUserManager()

    def __str__(self):
        return self.username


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
