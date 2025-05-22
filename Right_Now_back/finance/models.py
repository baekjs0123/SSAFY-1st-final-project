from django.db import models
from django.conf import settings

class Product(models.Model):
    """예적금 금융 상품 정보"""
    name = models.CharField("상품명", max_length=255)
    bank = models.CharField("은행명", max_length=255)
    interest_rate = models.DecimalField("금리(%)", max_digits=5, decimal_places=2)
    min_duration = models.PositiveIntegerField("최소 기간(월)")
    max_duration = models.PositiveIntegerField("최대 기간(월)")

    class Meta:
        verbose_name = "금융 상품"
        verbose_name_plural = "금융 상품 목록"

    def __str__(self):
        return f"{self.bank} - {self.name}"


class Enrollment(models.Model):
    """회원의 금융 상품 가입 내역"""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="enrollments",
        verbose_name="회원"
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="enrollments",
        verbose_name="상품"
    )
    enrollment_date = models.DateTimeField("가입일시", auto_now_add=True)

    class Meta:
        unique_together = ('user', 'product')
        verbose_name = "가입 내역"
        verbose_name_plural = "가입 내역 목록"

    def __str__(self):
        return f"{self.user.username} → {self.product.name}"
    

class Portfolio(models.Model):
    """회원 포트폴리오 (저축 성향 등)"""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="portfolios",
        verbose_name="회원"
    )
    savings_tendency = models.CharField("저축 성향", max_length=255)
    favorite_bank = models.CharField("최애 은행", max_length=255)

    class Meta:
        verbose_name = "포트폴리오"
        verbose_name_plural = "포트폴리오 목록"

    def __str__(self):
        return f"{self.user.username} 포트폴리오"
