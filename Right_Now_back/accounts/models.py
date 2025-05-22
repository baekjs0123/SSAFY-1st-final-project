from django.contrib.auth.models import AbstractUser
from django.db import models


from django.utils import timezone
import random
import string
from datetime import timedelta




class CustomUser(AbstractUser):
    """회원 사용자 모델 확장"""
    age = models.PositiveIntegerField("나이", null=True, blank=True)
    current_assets = models.DecimalField("현재 자산", max_digits=15, decimal_places=2, null=True, blank=True)
    salary = models.DecimalField("연봉", max_digits=15, decimal_places=2, null=True, blank=True)
    # 가입한 상품 목록 필드 추가 (쉼표로 구분된 텍스트)
    enrolled_products = models.TextField("가입 상품 목록", blank=True, null=True)

    def __str__(self):
        return self.username
    
    def get_enrolled_products(self):
        """가입 상품 목록을 리스트로 반환"""
        if not self.enrolled_products:
            return []
        return self.enrolled_products.split(',')
    
    def add_product(self, product_id):
        """상품 추가"""
        products = self.get_enrolled_products()
        if str(product_id) not in products:
            products.append(str(product_id))
            self.enrolled_products = ','.join(products)
            self.save()

class EmailVerification(models.Model):
    """이메일 인증 코드"""
    user = models.ForeignKey(
        CustomUser, 
        on_delete=models.CASCADE,
        related_name="verifications",
        verbose_name="회원"
    )
    code = models.CharField("인증 코드", max_length=6)
    created_at = models.DateTimeField("생성 시간", auto_now_add=True)
    expires_at = models.DateTimeField("만료 시간")
    is_verified = models.BooleanField("인증 여부", default=False)
    
    class Meta:
        verbose_name = "이메일 인증"
        verbose_name_plural = "이메일 인증 목록"
    
    def __str__(self):
        return f"{self.user.username} - {self.code}"
    
    @classmethod
    def generate_code(cls, user, expiry_minutes=10):
        """인증 코드 생성 및 반환"""
        # 이전 코드 모두 만료 처리
        cls.objects.filter(user=user, is_verified=False).update(is_verified=True)
        
        # 6자리 난수 생성
        code = ''.join(random.choices(string.digits, k=6))
        expires_at = timezone.now() + timedelta(minutes=expiry_minutes)
        
        # 인증 코드 저장
        verification = cls.objects.create(
            user=user,
            code=code,
            expires_at=expires_at
        )
        return verification
    
    def is_valid(self):
        """인증 코드가 유효한지 확인"""
        return not self.is_verified and self.expires_at > timezone.now()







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
