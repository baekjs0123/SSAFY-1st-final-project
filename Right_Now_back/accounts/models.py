from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    """회원 사용자 모델 확장"""
    age = models.PositiveIntegerField("나이", null=True, blank=True)
    current_assets = models.DecimalField("현재 자산", max_digits=15, decimal_places=2, null=True, blank=True)
    salary = models.DecimalField("연봉", max_digits=15, decimal_places=2, null=True, blank=True)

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
