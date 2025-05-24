from django.db import models
from django.conf import settings


class DepositProducts(models.Model):
    JOIN_DENY_CHOICES = [
        (1, '제한없음'),
        (2, '서민전용'),
        (3, '일부제한'),
    ]

    fin_prdt_cd = models.TextField(unique=True, db_column='fin_prdt_cd')
    kor_co_nm = models.TextField(db_column='kor_co_nm')
    fin_prdt_nm = models.TextField(db_column='fin_prdt_nm')
    etc_note = models.TextField(db_column='etc_note')
    join_deny = models.IntegerField(choices=JOIN_DENY_CHOICES, db_column='join_deny', help_text="가입 제한: 1-제한없음, 2-서민전용, 3-일부제한")
    join_member = models.TextField(db_column='join_member', help_text="가입대상")
    join_way = models.TextField(db_column='join_way', help_text="가입방법")
    spcl_cnd = models.TextField(db_column='spcl_cnd', help_text="우대조건")

    class Meta:
        verbose_name = "예금 상품"
        verbose_name_plural = "예금 상품 목록"

    def __str__(self):
        return f"{self.kor_co_nm} - {self.fin_prdt_nm}"


class DepositOptions(models.Model):
    product = models.ForeignKey(DepositProducts, on_delete=models.CASCADE)
    fin_prdt_cd = models.CharField(max_length=100)
    intr_rate_type_nm = models.CharField(max_length=100)
    intr_rate = models.FloatField()
    intr_rate2 = models.FloatField()
    save_trm = models.IntegerField()

    class Meta:
        verbose_name = "예금 옵션"
        verbose_name_plural = "예금 옵션 목록"

    def __str__(self):
        return f"{self.product.fin_prdt_nm} - {self.save_trm}개월 ({self.intr_rate}%)"


class SavingProducts(models.Model):
    JOIN_DENY_CHOICES = [
        (1, '제한없음'),
        (2, '서민전용'),
        (3, '일부제한'),
    ]

    fin_prdt_cd = models.TextField(unique=True, db_column='fin_prdt_cd')
    kor_co_nm = models.TextField(db_column='kor_co_nm')
    fin_prdt_nm = models.TextField(db_column='fin_prdt_nm')
    etc_note = models.TextField(db_column='etc_note')
    join_deny = models.IntegerField(choices=JOIN_DENY_CHOICES, db_column='join_deny', help_text="가입 제한: 1-제한없음, 2-서민전용, 3-일부제한")
    join_member = models.TextField(db_column='join_member', help_text="가입대상")
    join_way = models.TextField(db_column='join_way', help_text="가입방법")
    spcl_cnd = models.TextField(db_column='spcl_cnd', help_text="우대조건")
    mtrt_int = models.TextField(db_column='mtrt_int', help_text="만기 후 이자율", null=True, blank=True)

    class Meta:
        verbose_name = "적금 상품"
        verbose_name_plural = "적금 상품 목록"

    def __str__(self):
        return f"{self.kor_co_nm} - {self.fin_prdt_nm}"


class SavingOptions(models.Model):
    product = models.ForeignKey(SavingProducts, on_delete=models.CASCADE)
    fin_prdt_cd = models.CharField(max_length=100)
    intr_rate_type_nm = models.CharField(max_length=100)
    intr_rate = models.FloatField()
    intr_rate2 = models.FloatField()
    save_trm = models.IntegerField()
    rsrv_type_nm = models.CharField(max_length=100, null=True, blank=True)

    class Meta:
        verbose_name = "적금 옵션"
        verbose_name_plural = "적금 옵션 목록"

    def __str__(self):
        return f"{self.product.fin_prdt_nm} - {self.save_trm}개월 ({self.intr_rate}%)"


class UserSubscription(models.Model):
    """사용자가 가입한 예적금 상품"""
    
    PRODUCT_TYPE_CHOICES = [
        ('deposit', '예금'),
        ('saving', '적금'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='finance_subscriptions', verbose_name="사용자")
    product_type = models.CharField(max_length=10, choices=PRODUCT_TYPE_CHOICES, verbose_name="상품 유형")
    product_code = models.CharField(max_length=100, verbose_name="상품 코드")
    product_name = models.CharField(max_length=200, verbose_name="상품명")
    bank_name = models.CharField(max_length=100, verbose_name="은행명")
    interest_rate = models.FloatField(verbose_name="기본 금리", null=True, blank=True)
    max_interest_rate = models.FloatField(verbose_name="최고 금리", null=True, blank=True)
    save_term = models.IntegerField(verbose_name="저축 기간 (개월)", null=True, blank=True)
    subscribed_at = models.DateTimeField(auto_now_add=True, verbose_name="가입일")
    
    class Meta:
        unique_together = ('user', 'product_code', 'product_type')
        verbose_name = "사용자 가입 상품"
        verbose_name_plural = "사용자 가입 상품 목록"
        ordering = ['-subscribed_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.product_name}"
